document.addEventListener("DOMContentLoaded", function() {
    const uploadForm = document.getElementById("upload-form");
    const fileInput = document.getElementById("file-input");
    const messageBox = document.getElementById("message-box");

    uploadForm.addEventListener("submit", function(event) {
        event.preventDefault();
        const file = fileInput.files[0];

        if (!file) {
            messageBox.textContent = "Please select a file to upload.";
            return;
        }

        const formData = new FormData();
        formData.append("file", file);

        fetch("/upload", {
            method: "POST",
            body: formData
        })
        .then(response => response.json())
        .then(data => {
            if (data.success) {
                messageBox.textContent = "File uploaded successfully!";
            } else {
                messageBox.textContent = "Error uploading file: " + data.error;
            }
        })
        .catch(error => {
            messageBox.textContent = "Error: " + error.message;
        });
    });
});