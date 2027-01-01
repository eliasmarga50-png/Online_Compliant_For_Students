


// FORM VALIDATION SCRIPT

document.addEventListener("DOMContentLoaded", function () {

    const forms = document.querySelectorAll("form");

    forms.forEach(form => {
        form.addEventListener("submit", function (e) {

            let valid = true;

            const inputs = form.querySelectorAll("input, textarea");

            inputs.forEach(input => {

                // Remove old error
                const existingError = input.nextElementSibling;
                if (existingError && existingError.classList.contains("error-text")) {
                    existingError.remove();
                }

                // Check empty fields
                if (input.value.trim() === "") {
                    valid = false;

                    const error = document.createElement("small");
                    error.className = "error-text";
                    error.style.color = "red";
                    error.innerText = `${input.name} is required`;

                    input.after(error);
                }

                // Username length check
                if (input.name === "username" && input.value.length < 3) {
                    valid = false;

                    const error = document.createElement("small");
                    error.className = "error-text";
                    error.style.color = "red";
                    error.innerText = "Username must be at least 3 characters";

                    input.after(error);
                }

                // Password length check
                if (input.type === "password" && input.value.length < 5) {
                    valid = false;

                    const error = document.createElement("small");
                    error.className = "error-text";
                    error.style.color = "red";
                    error.innerText = "Password must be at least 5 characters";

                    input.after(error);
                }
            });

            if (!valid) {
                e.preventDefault();
            }
        });
    });
});