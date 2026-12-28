const API = "http://127.0.0.1:5000/api";


// API REQUEST FUNCTION
async function apiRequest(url, options = {}) {

    const response = await fetch(API + url, {

        ...options,

        headers: {
            "Content-Type": "application/json",
            ...(options.headers || {})
        }

    });

    const result = await response.json();

    if (!response.ok) {

        throw new Error(
            result.message || "Something went wrong"
        );

    }

    return result;

}


// DISPLAY MESSAGE
function showMessage(id, message, success = false) {

    const element = document.getElementById(id);

    if (!element) return;

    element.textContent = message;

    element.style.color = success
        ? "#55dca4"
        : "#ff8585";

}


// STUDENT REGISTRATION
const registerForm = document.getElementById("registerForm");

if (registerForm) {

    registerForm.addEventListener("submit", async function(event) {

        event.preventDefault();

        const formData = new FormData(registerForm);

        const studentData = Object.fromEntries(
            formData.entries()
        );

        try {

            const result = await apiRequest(
                "/register",
                {
                    method: "POST",
                    body: JSON.stringify(studentData)
                }
            );

            showMessage(
                "registerMessage",
                result.message,
                true
            );

            document.getElementById("examToken").textContent =
                result.exam_token;

            document.getElementById("tokenBox")
                .classList.remove("hidden");

            registerForm.reset();

        }

        catch(error) {

            showMessage(
                "registerMessage",
                error.message
            );

        }

    });

}


// COPY EXAM TOKEN
document.getElementById("copyToken")
    ?.addEventListener("click", async function() {

        const token = document.getElementById("examToken")
            .textContent;

        try {

            await navigator.clipboard.writeText(token);

            showMessage(
                "registerMessage",
                "Exam token copied successfully",
                true
            );

        }

        catch(error) {

            showMessage(
                "registerMessage",
                "Please select and copy the token manually"
            );

        }

    });


// STUDENT LOGIN
const loginForm = document.getElementById("loginForm");

if (loginForm) {

    loginForm.addEventListener("submit", async function(event) {

        event.preventDefault();

        const formData = new FormData(loginForm);

        const loginData = Object.fromEntries(
            formData.entries()
        );

        try {

            const result = await apiRequest(
                "/login",
                {
                    method: "POST",
                    body: JSON.stringify(loginData)
                }
            );

            localStorage.setItem(
                "qexam_session",
                result.session_token
            );

            window.location.href = "dashboard.html";

        }

        catch(error) {

            showMessage(
                "loginMessage",
                error.message
            );

        }

    });

}


// STUDENT DASHBOARD
const studentDetails = document.getElementById(
    "studentDetails"
);

if (studentDetails) {

    const session = localStorage.getItem(
        "qexam_session"
    );

    if (!session) {

        window.location.href = "login.html";

    } else {

        apiRequest(
            "/me",
            {
                headers: {
                    "X-Session-Token": session
                }
            }
        )

        .then(function(result) {

            const student = result.student;

            document.getElementById("welcome")
                .textContent =
                "Welcome " + student.full_name;

            const fields = {

                "Full Name": student.full_name,

                "Roll Number": student.roll_number,

                "Email": student.email,

                "College": student.college,

                "Department": student.department,

                "Examination": student.exam_name,

                "Exam Center": student.exam_center,

                "Exam Date": student.exam_date

            };

            studentDetails.innerHTML = Object.entries(fields)
                .map(([key, value]) => {

                    const div = document.createElement("div");

                    const strong = document.createElement("strong");

                    strong.textContent = key + ": ";

                    div.appendChild(strong);

                    div.appendChild(
                        document.createTextNode(value || "Not provided")
                    );

                    return div.outerHTML;

                }).join("");

        })

        .catch(function(error) {

            localStorage.removeItem("qexam_session");

            window.location.href = "login.html";

        });

    }

}


// LOGOUT
document.getElementById("logoutButton")
    ?.addEventListener("click", function() {

        localStorage.removeItem("qexam_session");

        window.location.href = "login.html";

    });


// EXAM TOKEN VERIFICATION
const verifyForm = document.getElementById("verifyForm");

if (verifyForm) {

    verifyForm.addEventListener("submit", async function(event) {

        event.preventDefault();

        const formData = new FormData(verifyForm);

        const verifyData = Object.fromEntries(
            formData.entries()
        );

        try {

            const result = await apiRequest(
                "/exam/verify",
                {
                    method: "POST",
                    body: JSON.stringify(verifyData)
                }
            );

            showMessage(
                "verifyMessage",
                result.message + " Student: " +
                result.student.full_name,
                true
            );

        }

        catch(error) {

            showMessage(
                "verifyMessage",
                error.message
            );

        }

    });

}