
"use strict";

// =============================================
// 1. CONFIGURATION
// =============================================

const API_URL = "http://127.0.0.1:8000";

// =============================================
// 2. GET HTML ELEMENTS
// =============================================

const pdfFile = document.getElementById("pdfFile");
const uploadBtn = document.getElementById("uploadBtn");
const uploadStatus = document.getElementById("uploadStatus");
const uploadProgress = document.getElementById("uploadProgress");

const questionInput = document.getElementById("questionInput");
const sendBtn = document.getElementById("sendBtn");
const chatMessages = document.getElementById("chatMessages");

const requiredElements = [
    pdfFile,
    uploadBtn,
    uploadStatus,
    uploadProgress,
    questionInput,
    sendBtn,
    chatMessages
].every(Boolean);

// =============================================
// 3. HELPER: DISPLAY CHAT MESSAGES
// =============================================

function addMessage(message, sender) {

    const messageDiv = document.createElement("div");

    messageDiv.className =
        sender === "user" ? "user-message" : "bot-message";

    messageDiv.textContent = message;

    chatMessages.appendChild(messageDiv);

    chatMessages.scrollTop = chatMessages.scrollHeight;
}

function setUploadStatus(message, status) {
    uploadStatus.textContent = message;
    uploadStatus.className = status ? `status-${status}` : "";
}

async function readResponse(response) {
    const responseText = await response.text();
    let data = {};

    if (responseText) {
        try {
            data = JSON.parse(responseText);
        } catch {
            data = { detail: responseText };
        }
    }

    if (!response.ok) {
        const detail = data.detail;
        const message = Array.isArray(detail)
            ? detail.map(item => item.msg || JSON.stringify(item)).join("; ")
            : detail || `Request failed with status ${response.status}.`;

        throw new Error(message);
    }

    return data;
}

// =============================================
// 4. HELPER: CHECK BACKEND CONNECTION
// =============================================

async function checkBackend() {

    try {

        const response = await fetch(`${API_URL}/`);

        if (!response.ok) {
            throw new Error("Backend is not responding.");
        }

        return true;

    } catch (error) {

        console.error("Backend connection error:", error);

        throw new Error(
            `Cannot connect to the FastAPI backend at ${API_URL}. Check that it is running and that the frontend is served from localhost.`
        );
    }
}

// =============================================
// 5. UPLOAD MULTIPLE PDF FILES
// =============================================

async function uploadPdfs() {

    const files = Array.from(pdfFile.files);

    // Check file selection
    if (files.length === 0) {
        setUploadStatus("Please select at least one PDF.", "error");
        return;
    }

    // Validate all selected files
    const invalidFiles = files.filter(
        file => !file.name.toLowerCase().endsWith(".pdf")
    );

    if (invalidFiles.length > 0) {
        setUploadStatus(
            `Only PDF files are supported. Invalid files: ${invalidFiles.map(file => file.name).join(", ")}`,
            "error"
        );
        return;
    }

    uploadBtn.disabled = true;
    uploadBtn.textContent = "Processing...";
    uploadProgress.hidden = false;
    uploadProgress.value = 0;

    const successfulFiles = [];
    const failures = [];

    try {
        await checkBackend();

        for (let i = 0; i < files.length; i++) {
            const file = files[i];
            setUploadStatus(
                `Processing PDF ${i + 1} of ${files.length}: ${file.name}`,
                "info"
            );

            try {
                const formData = new FormData();
                formData.append("file", file);

                const response = await fetch(`${API_URL}/upload`, {
                    method: "POST",
                    body: formData
                });

                const data = await readResponse(response);
                successfulFiles.push(file.name);
                console.log(`${file.name} processed successfully.`, data);

            } catch (error) {
                failures.push(`${file.name}: ${error.message}`);
                console.error(`Error processing ${file.name}:`, error);
            }

            uploadProgress.value = Math.round(((i + 1) / files.length) * 100);
        }

        const summary =
            `${successfulFiles.length} of ${files.length} PDF(s) processed successfully.`;
        const finalStatus = failures.length > 0
            ? `${summary}\nFailed: ${failures.join(" | ")}`
            : summary;

        setUploadStatus(finalStatus, failures.length > 0 ? "error" : "success");

        if (successfulFiles.length > 0) {
            addMessage(
                `${successfulFiles.length} PDF(s) processed successfully. You can now ask questions about all processed documents.`,
                "bot"
            );
        }

        if (failures.length > 0) {
            addMessage(`Some PDFs could not be processed: ${failures.join(" | ")}`, "bot");
        }

    } catch (error) {
        setUploadStatus(error.message, "error");
        console.error("Upload process error:", error);

    } finally {
        uploadBtn.disabled = false;
        uploadBtn.textContent = "Upload PDFs";
    }

}

// =============================================
// 6. SEND QUESTION TO RAG BACKEND
// =============================================

async function sendQuestion() {

    const question = questionInput.value.trim();

    if (!question || sendBtn.disabled) {
        return;
    }

    // Display user's question
    addMessage(question, "user");

    questionInput.value = "";

    sendBtn.disabled = true;
    sendBtn.textContent = "Thinking...";

    // Add temporary loading message
    const loadingMessage = document.createElement("div");

    loadingMessage.className = "bot-message";
    loadingMessage.textContent = "Thinking...";

    chatMessages.appendChild(loadingMessage);

    chatMessages.scrollTop = chatMessages.scrollHeight;

    try {

        const response = await fetch(`${API_URL}/ask`, {

            method: "POST",

            headers: {
                "Content-Type": "application/json"
            },

            body: JSON.stringify({
                question: question
            })

        });

        const data = await readResponse(response);

        loadingMessage.textContent = data.answer;

    } catch (error) {

        console.error("Question error:", error);

        loadingMessage.textContent =
            "Error: " + error.message;

    } finally {

        sendBtn.disabled = false;
        sendBtn.textContent = "Send";

        questionInput.focus();

        chatMessages.scrollTop = chatMessages.scrollHeight;
    }

}

// =============================================
// 7. SEND BUTTON EVENT
// =============================================

if (requiredElements) {
    uploadBtn.addEventListener("click", uploadPdfs);
    sendBtn.addEventListener("click", sendQuestion);

    questionInput.addEventListener("keydown", function (event) {
        if (event.key === "Enter" && !event.shiftKey) {
            event.preventDefault();
            sendQuestion();
        }
    });

    console.log("All chatbot event listeners initialized.");
} else {
    console.error("Required HTML elements are missing. Check the IDs in index.html.");
}
