import "jsr:@supabase/functions-js/edge-runtime.d.ts";
import Stripe from "npm:stripe@17.7.0";
import { createClient } from "jsr:@supabase/supabase-js@2";
import {
  computeExtendedPeriodEndIso,
  isPlanInterval,
  PLAN_CATALOG,
  resolvePlanIntervalFromAmountCents,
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

  const subtotalCents = Number(session.amount_subtotal ?? 0);
  const totalCents = Number(session.amount_total ?? 0);
  const effectiveCents = subtotalCents > 0 ? subtotalCents : totalCents;
  return resolvePlanIntervalFromAmountCents(effectiveCents);
}

function resolveInvoicePeriodRange(invoice: Stripe.Invoice): { maxEndUnix: number; durationDays: number } {
  const lines = invoice.lines?.data ?? [];
  let maxEnd = 0;
  let maxDurationDays = 0;
  for (const line of lines) {
    const start = Number(line?.period?.start ?? 0);
    const end = Number(line?.period?.end ?? 0);
    if (Number.isFinite(end) && end > maxEnd) {
      maxEnd = end;
    }
    if (Number.isFinite(start) && Number.isFinite(end) && end > start) {
      const days = (end - start) / 86400;
      if (days > maxDurationDays) maxDurationDays = days;
    }
  }
  return { maxEndUnix: maxEnd, durationDays: maxDurationDays };
}

function resolvePlanIntervalFromDurationDays(days: number): PlanInterval | null {
  if (!Number.isFinite(days) || days < 20) return null;
  if (days >= 330) return "year";
  if (days >= 150) return "semester";
  if (days >= 75) return "quarter";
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

        amountUsd = invoice.amount_paid ? invoice.amount_paid / 100 : null;

        // Ignore the initial invoice already processed by checkout.session.completed
        if (!subId || invoice.billing_reason === "subscription_create") {
          if (invoice.customer_email) {
            const { data: profileMatch } = await supabaseAdmin
              .from("profiles")
              .select("id")
              .eq("email", invoice.customer_email.toLowerCase())
              .maybeSingle();
            affectedUserId = profileMatch?.id ?? null;
          }
          break;
        }

        const customerId =
          typeof invoice.customer === "string"
            ? invoice.customer
            : invoice.customer?.id ?? null;

        let { data: existingSub } = await supabaseAdmin
          .from("subscriptions")
          .select("user_id, status, plan_interval, trial_ends_at, current_period_end")
          .eq("stripe_subscription_id", subId)
          .maybeSingle();

        if (!existingSub && customerId) {
          const { data: byCustomer } = await supabaseAdmin
            .from("subscriptions")
            .select("user_id, status, plan_interval, trial_ends_at, current_period_end")
            .eq("stripe_customer_id", customerId)
            .maybeSingle();
          existingSub = byCustomer;
        }

        const { maxEndUnix, durationDays } = resolveInvoicePeriodRange(invoice);
        let periodEndUnix = maxEndUnix;
        let cancelAtEnd = false;
        let metaUserId: string | null = null;
        let subMetaInterval: unknown = null;

        if (stripe) {
          try {
            const sub = await stripe.subscriptions.retrieve(subId);
            periodEndUnix = Math.max(periodEndUnix, Number(sub.current_period_end ?? 0));
            cancelAtEnd = Boolean(sub.cancel_at_period_end);
            metaUserId = sub.metadata?.user_id ?? null;
            subMetaInterval = sub.metadata?.plan_interval ?? null;
          } catch (subErr) {
            console.warn("[stripe-webhook] Optional invoice sub retrieve skipped:", subErr);
          }
        }

        const subtotalCents = Number(invoice.subtotal ?? 0);
        const paidCents = Number(invoice.amount_paid ?? 0);
        const effectiveCents = subtotalCents > 0 ? subtotalCents : paidCents;
        const amountDerivedInterval = resolvePlanIntervalFromAmountCents(effectiveCents);
        const durationDerivedInterval = resolvePlanIntervalFromDurationDays(durationDays);

        let resolvedInterval: PlanInterval;
        if (isPlanInterval(subMetaInterval)) {
          resolvedInterval = subMetaInterval;
        } else if (durationDerivedInterval) {
          resolvedInterval = durationDerivedInterval;
        } else if (effectiveCents >= 4500) {
          resolvedInterval = amountDerivedInterval;
        } else if (isPlanInterval(existingSub?.plan_interval)) {
          resolvedInterval = existingSub.plan_interval;
        } else {
          resolvedInterval = amountDerivedInterval;
        }

        const planDays = PLAN_CATALOG[resolvedInterval].days;
        const existingEndMs = existingSub?.current_period_end
          ? Date.parse(existingSub.current_period_end)
          : NaN;

        let newEndMs: number;
        if (periodEndUnix > 0) {
          const stripeEndMs = periodEndUnix * 1000;
          newEndMs = Number.isFinite(existingEndMs)
            ? Math.max(stripeEndMs, existingEndMs)
            : stripeEndMs;
        } else {
          newEndMs = Date.parse(computeExtendedPeriodEndIso(existingSub ?? null, planDays));
        }

        const newEndIso = new Date(newEndMs).toISOString();
        const targetUserId = existingSub?.user_id ?? metaUserId ?? null;

        if (targetUserId) {
          await supabaseAdmin
            .from("subscriptions")
            .update({
              status: "active",
              plan_interval: resolvedInterval,
              stripe_subscription_id: subId,
              current_period_end: newEndIso,
              cancel_at_period_end: cancelAtEnd,
              updated_at: new Date().toISOString(),
            })
            .eq("user_id", targetUserId);
          affectedUserId = targetUserId;
        } else {
          const { data: updatedRows } = await supabaseAdmin
            .from("subscriptions")
            .update({
              status: "active",
              plan_interval: resolvedInterval,
              current_period_end: newEndIso,
              cancel_at_period_end: cancelAtEnd,
              updated_at: new Date().toISOString(),
            })
            .eq("stripe_subscription_id", subId)
            .select("user_id");
          affectedUserId = updatedRows?.[0]?.user_id ?? null;
        }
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

        const { data: existingSub } = await supabaseAdmin
          .from("subscriptions")
          .select("user_id, status, plan_interval, current_period_end")
          .eq("stripe_subscription_id", sub.id)
          .maybeSingle();

        let mappedStatus = "active";
        if (sub.status === "past_due" || sub.status === "unpaid") {
          mappedStatus = "past_due";
        } else if (sub.status === "canceled" || sub.status === "incomplete_expired") {
          mappedStatus = "canceled";
        } else if (sub.status === "trialing") {
          const isDeferredPaidSub =
            existingSub?.status === "active" ||
            Boolean(sub.trial_end && sub.trial_end * 1000 - Date.now() > 14 * 86_400_000);
          mappedStatus = isDeferredPaidSub ? "active" : "trialing";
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

        if (isPlanInterval(sub.metadata?.plan_interval)) {
          updatePayload.plan_interval = sub.metadata.plan_interval;
        }

        if (endUnix) {
          const stripeEndMs = endUnix * 1000;
          const existingEndMs = existingSub?.current_period_end
            ? Date.parse(existingSub.current_period_end)
            : NaN;
          if (!Number.isFinite(existingEndMs) || stripeEndMs > existingEndMs) {
            updatePayload.current_period_end = new Date(stripeEndMs).toISOString();
          }
        }

        const { data: updatedRows } = await supabaseAdmin
          .from("subscriptions")
          .update(updatePayload)
          .eq("stripe_subscription_id", sub.id)
          .select("user_id");

        affectedUserId = updatedRows?.[0]?.user_id ?? existingSub?.user_id ?? sub.metadata?.user_id ?? null;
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
