const API_BASE_URL = window.location.origin.includes("5000")
    ? window.location.origin
    : "http://127.0.0.1:5000";

const chatBox = document.getElementById("chat-box");
const chatForm = document.getElementById("chat-form");
const userInput = document.getElementById("user-input");
const sendButton = document.getElementById("send-button");
const resetButton = document.getElementById("reset-chat");
const sessionId = window.crypto && crypto.randomUUID ? crypto.randomUUID() : String(Date.now());

function addMessage(text, sender) {
    const row = document.createElement("div");
    row.className = `message-row ${sender}`;

    const bubble = document.createElement("div");
    bubble.className = `message ${sender}`;
    bubble.textContent = text;

    row.appendChild(bubble);
    chatBox.appendChild(row);
    chatBox.scrollTop = chatBox.scrollHeight;
    return row;
}

function addTypingIndicator() {
    const row = document.createElement("div");
    row.className = "message-row bot";
    row.innerHTML = `
        <div class="message bot">
            <span class="typing" aria-label="Bot is typing">
                <span></span><span></span><span></span>
            </span>
        </div>
    `;
    chatBox.appendChild(row);
    chatBox.scrollTop = chatBox.scrollHeight;
    return row;
}

async function sendMessage(message) {
    addMessage(message, "user");
    userInput.value = "";
    userInput.style.height = "auto";
    sendButton.disabled = true;
    const typingIndicator = addTypingIndicator();

    try {
        const response = await fetch(`${API_BASE_URL}/chat`, {
            method: "POST",
            headers: {
                "Content-Type": "application/json"
            },
            body: JSON.stringify({
                message,
                session_id: sessionId
            })
        });

        const data = await response.json();
        typingIndicator.remove();

        if (!response.ok) {
            addMessage(data.error || "Something went wrong. Please try again.", "bot");
            return;
        }

        addMessage(data.response, "bot");
    } catch (error) {
        typingIndicator.remove();
        addMessage("I could not reach the backend. Please make sure Flask is running on port 5000.", "bot");
    } finally {
        sendButton.disabled = false;
        userInput.focus();
    }
}

chatForm.addEventListener("submit", (event) => {
    event.preventDefault();
    const message = userInput.value.trim();
    if (message) {
        sendMessage(message);
    }
});

userInput.addEventListener("input", () => {
    userInput.style.height = "auto";
    userInput.style.height = `${Math.min(userInput.scrollHeight, 140)}px`;
});

userInput.addEventListener("keydown", (event) => {
    if (event.key === "Enter" && !event.shiftKey) {
        event.preventDefault();
        chatForm.requestSubmit();
    }
});

resetButton.addEventListener("click", () => {
    chatBox.innerHTML = "";
    sendMessage("reset");
});

addMessage("Hello! I am your career guidance assistant. What is your current qualification?", "bot");
