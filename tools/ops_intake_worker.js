/**
 * Cloudflare Worker intake endpoint for swapnilsingh.co.in/contact.html.
 *
 * Matches the JSON payload sent by assets/v3/brief.js when `data-endpoint` is set:
 *   { name, email, type, stack, budget, timeline, nda, summary }
 *
 * Configure secrets in Cloudflare dashboard or via `wrangler secret put`:
 *   ALLOWED_ORIGIN   - "https://www.swapnilsingh.co.in"
 *   FORWARD_WEBHOOK  - Optional Zapier / n8n / Notion webhook URL
 *   RESEND_API_KEY   - Optional Resend API key for direct email delivery
 *   OWNER_EMAIL      - "swapnilsingh.ph@gmail.com"
 */
export default {
  async fetch(request, env) {
    const origin = request.headers.get("Origin") || "";
    const allowed = env.ALLOWED_ORIGIN || "https://www.swapnilsingh.co.in";
    const cors = {
      "Access-Control-Allow-Origin": origin === allowed ? origin : allowed,
      "Access-Control-Allow-Methods": "POST, OPTIONS",
      "Access-Control-Allow-Headers": "Content-Type, Accept",
    };

    if (request.method === "OPTIONS") {
      return new Response(null, { status: 204, headers: cors });
    }
    if (request.method !== "POST") {
      return new Response(JSON.stringify({ error: "Method not allowed" }), {
        status: 405,
        headers: { ...cors, "Content-Type": "application/json" },
      });
    }

    let payload;
    try {
      payload = await request.json();
    } catch {
      return new Response(JSON.stringify({ error: "Invalid JSON body" }), {
        status: 400,
        headers: { ...cors, "Content-Type": "application/json" },
      });
    }

    const name = String(payload.name || "").trim().slice(0, 160);
    const email = String(payload.email || "").trim().slice(0, 160);
    const type = String(payload.type || "").trim().slice(0, 160);
    const summary = String(payload.summary || "").trim().slice(0, 6000);
    if (!name || !email || !email.includes("@") || !type || !summary) {
      return new Response(JSON.stringify({ error: "Missing required fields" }), {
        status: 422,
        headers: { ...cors, "Content-Type": "application/json" },
      });
    }

    const record = {
      received_at: new Date().toISOString(),
      name,
      email,
      type,
      stack: String(payload.stack || "").trim().slice(0, 240),
      budget: String(payload.budget || "To scope on call").trim().slice(0, 120),
      timeline: String(payload.timeline || "").trim().slice(0, 120),
      nda: String(payload.nda || "").trim().slice(0, 120),
      summary,
    };

    const tasks = [];
    if (env.FORWARD_WEBHOOK) {
      tasks.push(
        fetch(env.FORWARD_WEBHOOK, {
          method: "POST",
          headers: { "Content-Type": "application/json" },
          body: JSON.stringify(record),
        })
      );
    }

    if (env.RESEND_API_KEY && env.OWNER_EMAIL) {
      const textBody = [
        `From: ${record.name} <${record.email}>`,
        `Track: ${record.type}`,
        `Stack: ${record.stack || "Not specified"}`,
        `Format: ${record.budget}`,
        `Timeline: ${record.timeline || "Not specified"}`,
        `NDA: ${record.nda || "Not specified"}`,
        "",
        record.summary,
      ].join("\n");

      tasks.push(
        fetch("https://api.resend.com/emails", {
          method: "POST",
          headers: {
            Authorization: `Bearer ${env.RESEND_API_KEY}`,
            "Content-Type": "application/json",
          },
          body: JSON.stringify({
            from: "Brief Intake <intake@swapnilsingh.co.in>",
            to: [env.OWNER_EMAIL],
            reply_to: record.email,
            subject: `Technical brief: ${record.type} (${record.name})`,
            text: textBody,
          }),
        })
      );
    }

    await Promise.all(tasks);
    return new Response(JSON.stringify({ ok: true, received_at: record.received_at }), {
      status: 200,
      headers: { ...cors, "Content-Type": "application/json" },
    });
  },
};
