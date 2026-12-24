const askBtn = document.getElementById("ask-btn");
const clearBtn = document.getElementById("clear-btn");
const empInput = document.getElementById("employee-id");
const questionInput = document.getElementById("question");
const errorBox = document.getElementById("error-box");
const responseCard = document.getElementById("response-card");
const answerText = document.getElementById("answer-text");
const sourceText = document.getElementById("source-text");
const actionText = document.getElementById("action-text");
const historyList = document.getElementById("history-list");

function showError(message) {
  errorBox.textContent = message;
  errorBox.classList.remove("hidden");
}

function clearError() {
  errorBox.textContent = "";
  errorBox.classList.add("hidden");
}

function renderHistory(history) {
  if (!history || history.length === 0) {
    historyList.innerHTML = '<p class="muted">No messages yet. Ask a question to get started!</p>';
    return;
  }
  historyList.innerHTML = "";
  history.forEach((item) => {
    const div = document.createElement("div");
    div.className = `msg ${item.role}`;
    const label = item.role === "user" ? "User: " : "Assistant: ";
    div.textContent = label + item.content;
    historyList.appendChild(div);
  });
}

askBtn.addEventListener("click", async () => {
  clearError();
  const question = questionInput.value.trim();
  const employee_id = empInput.value.trim();

  if (!question) {
    showError("Please enter a question.");
    return;
  }

  askBtn.disabled = true;
  askBtn.textContent = "Thinking...";

  try {
    const res = await fetch("/ask", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ employee_id, question }),
    });
    const data = await res.json();

    if (!res.ok) {
      showError(data.error || "Something went wrong.");
      return;
    }

    responseCard.classList.remove("hidden");
    answerText.textContent = data.answer;
    sourceText.textContent = (data.sources && data.sources.length > 0) ? data.sources.join(", ") : "None";
    actionText.textContent = data.action_taken || "-";
    renderHistory(data.history);
    questionInput.value = "";
  } catch (err) {
    showError("Could not connect to the server. Make sure Flask is running.");
  } finally {
    askBtn.disabled = false;
    askBtn.textContent = "Ask Assistant";
  }
});

clearBtn.addEventListener("click", async () => {
  clearError();
  try {
    await fetch("/clear", { method: "POST" });
    responseCard.classList.add("hidden");
    renderHistory([]);
  } catch (err) {
    showError("Could not clear conversation history.");
  }
});