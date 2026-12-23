const sessionId = "session-" + Math.random().toString(36).slice(2);
const messages = document.getElementById("messages");
const form = document.getElementById("chatForm");
const messageInput = document.getElementById("message");
const sendButton = form.querySelector("button");

function addBubble(text, role, sources=[]) {
  const item = document.createElement("article");
  item.className = `bubble ${role}`;
  item.textContent = text;
  if (sources.length) {
    const source = document.createElement("div");
    source.className = "sources";
    source.textContent = "Sources: " + sources.join(", ");
    item.appendChild(source);
  }
  messages.appendChild(item);
  messages.scrollTop = messages.scrollHeight;
}

form.addEventListener("submit", async (event) => {
  event.preventDefault();
  const message = messageInput.value.trim();
  if (!message) return;
  addBubble(message, "user");
  messageInput.value = "";
  sendButton.disabled = true;
  sendButton.textContent = "Thinking...";
  try {
    const response = await fetch("/chat", {
      method:"POST", headers:{"Content-Type":"application/json"},
      body:JSON.stringify({session_id:sessionId,message})
    });
    const data = await response.json();
    if (!response.ok) throw new Error(data.detail || "Unable to get an answer.");
    addBubble(data.answer, "assistant", data.sources || []);
    if (data.tools_used?.length) addBubble("Tools used: " + data.tools_used.join(", "), "assistant");
  } catch (error) {
    addBubble("Sorry, something went wrong: " + error.message, "assistant");
  } finally {
    sendButton.disabled = false;
    sendButton.textContent = "Send";
  }
});

document.getElementById("file").addEventListener("change", async (event) => {
  const file = event.target.files[0];
  if (!file) return;
  const status = document.getElementById("uploadStatus");
  status.textContent = "Uploading...";
  const formData = new FormData(); formData.append("file", file);
  try {
    const response = await fetch("/documents", {method:"POST",body:formData});
    const data = await response.json();
    if (!response.ok) throw new Error(data.detail || "Upload failed.");
    status.textContent = `${data.filename} uploaded (${data.chunks_added} chunks).`;
  } catch (error) { status.textContent = "Upload error: " + error.message; }
});

document.getElementById("draftBtn").addEventListener("click", async () => {
  const button = document.getElementById("draftBtn");
  const status = document.getElementById("draftStatus");
  button.disabled = true; status.textContent = "Creating draft...";
  try {
    const response = await fetch("/draft-email", {
      method:"POST",headers:{"Content-Type":"application/json"},
      body:JSON.stringify({session_id:sessionId,tone:document.getElementById("tone").value})
    });
    const data = await response.json();
    if (!response.ok) throw new Error(data.detail || "Draft generation failed.");
    document.getElementById("subject").value = data.subject;
    document.getElementById("body").value = data.body;
    status.textContent = "Draft created. Review and edit it; no email was sent.";
  } catch(error) { status.textContent = "Error: " + error.message; }
  finally { button.disabled = false; }
});
