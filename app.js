const messages = document.getElementById("messages");
const input = document.getElementById("messageInput");
const sendBtn = document.getElementById("sendBtn");
const typing = document.getElementById("typing");
const newChatBtn = document.getElementById("newChatBtn");
const clearBtn = document.getElementById("clearBtn");
const exportBtn = document.getElementById("exportBtn");
const suggestions = document.getElementById("suggestions");
const chatHistory = [];

function nowTime() {
  return new Date().toLocaleTimeString([], { hour: "2-digit", minute: "2-digit" });
}

function addMessage(text, role) {
  const bubble = document.createElement("article");
  bubble.className = `bubble ${role}`;

  const textNode = document.createElement("div");
  textNode.textContent = text;
  bubble.appendChild(textNode);

  const timeNode = document.createElement("div");
  timeNode.className = "msg-time";
  timeNode.textContent = nowTime();
  bubble.appendChild(timeNode);

  messages.insertBefore(bubble, typing);
  messages.scrollTop = messages.scrollHeight;
  chatHistory.push({ role, text, time: timeNode.textContent });
}

async function getBotReply(userText) {
  const response = await fetch("/api/chat", {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ message: userText })
  });
  if (!response.ok) {
    throw new Error("Server error");
  }
  return response.json();
}

async function loadSuggestions() {
  try {
    const response = await fetch("/api/suggestions");
    const data = await response.json();
    suggestions.innerHTML = "";
    data.suggestions.forEach((prompt) => {
      const chip = document.createElement("button");
      chip.className = "suggestion-chip";
      chip.textContent = prompt;
      chip.addEventListener("click", () => {
        input.value = prompt;
        sendMessage();
      });
      suggestions.appendChild(chip);
    });
  } catch (err) {
    suggestions.innerHTML = "";
  }
}

async function sendMessage() {
  const text = input.value.trim();
  if (!text) return;

  addMessage(text, "user");
  input.value = "";

  typing.style.display = "block";
  messages.scrollTop = messages.scrollHeight;

  try {
    const data = await getBotReply(text);
    setTimeout(() => {
      typing.style.display = "none";
      addMessage(data.reply, "bot");
    }, 700);
  } catch (err) {
    typing.style.display = "none";
    addMessage("Backend not reachable. Start Python server: python backend.py", "bot");
  }
}

function resetChat() {
  const existing = Array.from(messages.querySelectorAll(".bubble"));
  existing.forEach((el) => el.remove());
  chatHistory.length = 0;
  addMessage("Welcome to Chadurix. New premium business chat started.", "bot");
}

function exportChat() {
  if (!chatHistory.length) return;
  const lines = chatHistory.map((item) => `[${item.time}] ${item.role.toUpperCase()}: ${item.text}`);
  const blob = new Blob([lines.join("\n")], { type: "text/plain" });
  const url = URL.createObjectURL(blob);
  const link = document.createElement("a");
  link.href = url;
  link.download = "chadurix-chat.txt";
  link.click();
  URL.revokeObjectURL(url);
}

sendBtn.addEventListener("click", sendMessage);
input.addEventListener("keydown", (event) => {
  if (event.key === "Enter") sendMessage();
});
newChatBtn.addEventListener("click", resetChat);
clearBtn.addEventListener("click", resetChat);
exportBtn.addEventListener("click", exportChat);
loadSuggestions();
