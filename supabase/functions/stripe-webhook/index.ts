import "jsr:@supabase/functions-js/edge-runtime.d.ts";
import Stripe from "npm:stripe@17.7.0";
import { createClient } from "jsr:@supabase/supabase-js@2";
import {
  computeExtendedPeriodEndIso,
  isPlanInterval,
  PLAN_CATALOG,
  type PlanInterval,
} from "../_shared/pricing.ts";

function timingSafeEqualHex(a: string, b: string): boolean {
  if (a.length !== b.length) return false;
  let diff = 0;
  for (let i = 0; i < a.length; i++) {
    diff |= a.charCodeAt(i) ^ b.charCodeAt(i);
  }
  return diff === 0;
}

/**
 * Verifies Stripe webhook signature (`t=...,v1=...`) directly with Web Crypto HMAC-SHA256
 * so the webhook works with only STRIPE_WEBHOOK_SECRET (even without STRIPE_SECRET_KEY).
 */
async function verifyStripeWebhookSignature(
  rawBody: string,
  sigHeader: string,
  webhookSecret: string
): Promise<boolean> {
  let timestamp = "";
  const signatures: string[] = [];

  for (const part of sigHeader.split(",")) {
    const [k, v] = part.split("=");
    if (!k || !v) continue;
    const key = k.trim();
    const val = v.trim();
    if (key === "t") timestamp = val;
    if (key === "v1") signatures.push(val.toLowerCase());
  }

  if (!timestamp || signatures.length === 0) return false;

  const tsNum = Number(timestamp);
  if (!Number.isFinite(tsNum) || Math.abs(Date.now() / 1000 - tsNum) > 300) {
    return false;
  }

  const signedPayload = `${timestamp}.${rawBody}`;
  const cryptoKey = await crypto.subtle.importKey(
    "raw",
    new TextEncoder().encode(webhookSecret),
    { name: "HMAC", hash: "SHA-256" },
    false,
    ["sign"]
  );
  const mac = await crypto.subtle.sign(
    "HMAC",
    cryptoKey,
    new TextEncoder().encode(signedPayload)
  );
  const expectedHex = Array.from(new Uint8Array(mac))
    .map((b) => b.toString(16).padStart(2, "0"))
    .join("");

  return signatures.some((sig) => timingSafeEqualHex(sig, expectedHex));
}

function resolvePlanIntervalFromSession(session: Stripe.Checkout.Session): PlanInterval {
  const linkId =
    typeof session.payment_link === "string"
      ? session.payment_link
      : session.payment_link?.id ?? "";

  if (linkId) {
    if (linkId === Deno.env.get("STRIPE_LINK_YEAR")?.trim()) return "year";
    if (linkId === Deno.env.get("STRIPE_LINK_SEMESTER")?.trim()) return "semester";
    if (linkId === Deno.env.get("STRIPE_LINK_QUARTER")?.trim()) return "quarter";
    if (linkId === Deno.env.get("STRIPE_LINK_MONTH")?.trim()) return "month";
  }

  const metaInterval = session.metadata?.plan_interval;
  if (isPlanInterval(metaInterval)) return metaInterval;

  if (session.mode === "subscription") return "month";

  const amountCents = Number(session.amount_total ?? 0);
  if (amountCents >= 18000) return "year";
  if (amountCents >= 9500) return "semester";
  if (amountCents >= 4500) return "quarter";
  return "month";
}

Deno.serve(async (req: Request) => {
  if (req.method !== "POST") {
    return new Response("Method not allowed", { status: 405 });
  }

  const stripeKey = Deno.env.get("STRIPE_SECRET_KEY")?.trim() || "";
  const webhookSecret = Deno.env.get("STRIPE_WEBHOOK_SECRET")?.trim();
  const signature = req.headers.get("stripe-signature");

  if (!webhookSecret || !signature) {
    return new Response("Missing Stripe webhook secret or signature", { status: 400 });
  }

  try {
    const rawBody = await req.text();
    const isValidSig = await verifyStripeWebhookSignature(rawBody, signature, webhookSecret);
    if (!isValidSig) {
      return new Response("Webhook Error: Invalid signature", { status: 400 });
    }

    const event = JSON.parse(rawBody) as Stripe.Event;
    const stripe = stripeKey
      ? new Stripe(stripeKey, { httpClient: Stripe.createFetchHttpClient() })
      : null;

    const supabaseAdmin = createClient(
      Deno.env.get("SUPABASE_URL") ?? "",
      Deno.env.get("SUPABASE_SERVICE_ROLE_KEY") ?? ""
    );

    const eventKey = `stripe:${event.id}`;
    const { data: existingEvent } = await supabaseAdmin
      .from("payment_events")
      .select("event_key")
      .eq("event_key", eventKey)
      .maybeSingle();

    if (existingEvent) {
      return new Response(JSON.stringify({ received: true, duplicate: true }), {
        status: 200,
        headers: { "Content-Type": "application/json" },
      });
    }

    let affectedUserId: string | null = null;
    let amountUsd: number | null = null;

    switch (event.type) {
      case "checkout.session.completed": {
        const session = event.data.object as Stripe.Checkout.Session;
        const paymentOk =
          session.payment_status === "paid" ||
          session.payment_status === "no_payment_required";

        if (!paymentOk) {
          break;
        }

        const subId =
          typeof session.subscription === "string"
            ? session.subscription
            : session.subscription?.id ?? null;

        let userId =
          session.client_reference_id ||
          session.metadata?.user_id ||
          null;

        if (!userId && session.customer_details?.email) {
          const { data: profileMatch } = await supabaseAdmin
            .from("profiles")
            .select("id")
            .eq("email", session.customer_details.email.toLowerCase())
            .maybeSingle();
          if (profileMatch?.id) userId = profileMatch.id;
        }

        if (!userId) break;
        affectedUserId = userId;
        amountUsd = session.amount_total ? session.amount_total / 100 : null;

        const planInterval = resolvePlanIntervalFromSession(session);
        const planDays = PLAN_CATALOG[planInterval].days;

        const { data: existingSub } = await supabaseAdmin
          .from("subscriptions")
          .select("status, trial_ends_at, current_period_end")
          .eq("user_id", userId)
          .maybeSingle();

        let periodEndIso = computeExtendedPeriodEndIso(existingSub, planDays);

        if (stripe && subId) {
          try {
            const sub = await stripe.subscriptions.retrieve(subId);
            const stripeEndMs = sub.current_period_end * 1000;
            if (stripeEndMs > Date.parse(periodEndIso)) {
              periodEndIso = new Date(stripeEndMs).toISOString();
            }
          } catch (subErr) {
            console.warn("[stripe-webhook] Optional sub retrieve skipped:", subErr);
          }
        }

        const customerId =
          typeof session.customer === "string"
            ? session.customer
            : session.customer?.id ?? null;

        await supabaseAdmin.from("subscriptions").upsert(
          {
            user_id: userId,
            provider: "stripe",
            status: "active",
            plan_interval: planInterval,
            stripe_customer_id: customerId,
            stripe_subscription_id: subId,
            current_period_end: periodEndIso,
            cancel_at_period_end: false,
            updated_at: new Date().toISOString(),
          },
          { onConflict: "user_id" }
        );
        break;
      }

      case "invoice.paid": {
        const invoice = event.data.object as Stripe.Invoice;
        const subId =
          typeof invoice.subscription === "string"
            ? invoice.subscription
            : invoice.subscription?.id ?? null;

        // Ignore the initial invoice already processed by checkout.session.completed
        if (!subId || invoice.billing_reason === "subscription_create") {
          break;
        }

        let periodEndUnix = invoice.lines?.data?.[0]?.period?.end ?? 0;
        let cancelAtEnd = false;
        let metaUserId: string | null = null;

        if (stripe) {
          try {
            const sub = await stripe.subscriptions.retrieve(subId);
            periodEndUnix = periodEndUnix || sub.current_period_end;
            cancelAtEnd = Boolean(sub.cancel_at_period_end);
            metaUserId = sub.metadata?.user_id ?? null;
          } catch (subErr) {
            console.warn("[stripe-webhook] Optional invoice sub retrieve skipped:", subErr);
          }
        }

        const newEndIso = periodEndUnix
          ? new Date(periodEndUnix * 1000).toISOString()
          : new Date(Date.now() + 30 * 86_400_000).toISOString();
        amountUsd = invoice.amount_paid ? invoice.amount_paid / 100 : null;

        const { data: updatedRows } = await supabaseAdmin
          .from("subscriptions")
          .update({
            status: "active",
            plan_interval: "month",
            current_period_end: newEndIso,
            cancel_at_period_end: cancelAtEnd,
            updated_at: new Date().toISOString(),
          })
          .eq("stripe_subscription_id", subId)
          .select("user_id");

        affectedUserId = updatedRows?.[0]?.user_id ?? metaUserId ?? null;
        break;
      }

      case "invoice.payment_failed": {
        const invoice = event.data.object as Stripe.Invoice;
        const subId =
          typeof invoice.subscription === "string"
            ? invoice.subscription
            : invoice.subscription?.id ?? null;

        if (!subId) break;

        const { data: updatedRows } = await supabaseAdmin
          .from("subscriptions")
          .update({
            status: "past_due",
            updated_at: new Date().toISOString(),
          })
          .eq("stripe_subscription_id", subId)
          .select("user_id");

        affectedUserId = updatedRows?.[0]?.user_id ?? null;
        break;
      }

      case "customer.subscription.updated": {
        const sub = event.data.object as Stripe.Subscription;

        let mappedStatus = "active";
        if (sub.status === "past_due" || sub.status === "unpaid") {
          mappedStatus = "past_due";
        } else if (sub.status === "canceled" || sub.status === "incomplete_expired") {
          mappedStatus = "canceled";
        } else if (sub.status === "trialing") {
          mappedStatus = "trialing";
        }

        const endUnix =
          sub.status === "trialing" && sub.trial_end
            ? sub.trial_end
            : sub.current_period_end;

        const updatePayload: Record<string, unknown> = {
          status: mappedStatus,
          cancel_at_period_end: Boolean(sub.cancel_at_period_end),
          updated_at: new Date().toISOString(),
        };

        if (endUnix) {
          updatePayload.current_period_end = new Date(endUnix * 1000).toISOString();
        }

        const { data: updatedRows } = await supabaseAdmin
          .from("subscriptions")
          .update(updatePayload)
          .eq("stripe_subscription_id", sub.id)
          .select("user_id");

        affectedUserId = updatedRows?.[0]?.user_id ?? sub.metadata?.user_id ?? null;
        break;
      }

      case "customer.subscription.deleted": {
        const sub = event.data.object as Stripe.Subscription;
        const { data: updatedRows } = await supabaseAdmin
          .from("subscriptions")
          .update({
            status: "canceled",
            cancel_at_period_end: false,
            updated_at: new Date().toISOString(),
          })
          .eq("stripe_subscription_id", sub.id)
          .select("user_id");

        affectedUserId = updatedRows?.[0]?.user_id ?? sub.metadata?.user_id ?? null;
        break;
      }

      default:
        break;
    }

    await supabaseAdmin.from("payment_events").insert({
      event_key: eventKey,
      provider: "stripe",
      event_type: event.type,
      user_id: affectedUserId,
      status: "processed",
      amount_usd: amountUsd,
      raw_payload: { stripe_event_id: event.id, type: event.type },
    });

    return new Response(JSON.stringify({ received: true }), {
      status: 200,
      headers: { "Content-Type": "application/json" },
    });
  } catch (err) {
    const msg = err instanceof Error ? err.message : "Webhook verification failed";
    console.error("[stripe-webhook] Error:", msg);
    return new Response(`Webhook Error: ${msg}`, { status: 400 });
  }
});
