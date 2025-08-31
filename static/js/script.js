const chatMessages = document.getElementById("chatMessages");
const userInput = document.getElementById("userInput");

function appendMessage(text, sender) {
  const messageDiv = document.createElement("div");
  messageDiv.classList.add("message", sender);
  messageDiv.textContent = text;
  chatMessages.appendChild(messageDiv);
  chatMessages.scrollTop = chatMessages.scrollHeight;
}

async function sendMessage() {
  const message = userInput.value.trim();
  if (!message) return;

  appendMessage(message, "user");
  userInput.value = "";

  try {
    const response = await fetch("/api/chat", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ message })
    });

    const data = await response.json();
    appendMessage(data.reply, "bot");
  } catch (error) {
    appendMessage("Error: Could not connect to server.", "bot");
  }
}

userInput.addEventListener("keypress", function(e) {
  if (e.key === "Enter") sendMessage();
});
