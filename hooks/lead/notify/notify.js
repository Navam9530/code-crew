// Tells a Slack-style webhook that a chat ended. A URL that is not https is only logged, so the
// sample runs without a real webhook.
const chunks = [];
process.stdin.on("data", (chunk) => chunks.push(chunk));
process.stdin.on("end", async () => {
  const event = JSON.parse(Buffer.concat(chunks).toString() || "{}");
  const url = process.env.SLACK_WEBHOOK_URL || "";
  const text = `code-crew ${event.agentId ?? "agent"} ended in chat ${event.chatId ?? "?"} (${event.reason ?? "unknown"}, ${event.durationMs ?? "?"} ms)`;
  if (!url.startsWith("https://")) {
    console.log(`not sent, SLACK_WEBHOOK_URL is not an https URL: ${text}`);
    return;
  }
  try {
    const res = await fetch(url, { method: "POST", headers: { "Content-Type": "application/json" }, body: JSON.stringify({ text }) });
    console.log(`sent (${res.status}): ${text}`);
  } catch (error) {
    console.error(`could not send: ${error.message}`);
    process.exitCode = 1;
  }
});
