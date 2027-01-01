


// DASHBOARD SCRIPT

document.addEventListener("DOMContentLoaded", function () {

    console.log("Dashboard Loaded");

    // Toggle sidebar (if you add a button later)
    const toggleBtn = document.getElementById("toggleSidebar");
    const sidebar = document.querySelector(".sidebar");

    if (toggleBtn && sidebar) {
        toggleBtn.addEventListener("click", () => {
            sidebar.classList.toggle("hidden");
        });
    }

    // Simple stats animation
    const stats = document.querySelectorAll(".stat-box");

    stats.forEach(stat => {
        let target = parseInt(stat.innerText) || 0;
        let count = 0;

        const update = () => {
            const increment = Math.ceil(target / 20);

            if (count < target) {
                count += increment;
                stat.innerText = count;
                setTimeout(update, 50);
            } else {
                stat.innerText = target;
            }
        };

        update();
    });

    // Highlight active menu
    const links = document.querySelectorAll(".sidebar a");

    links.forEach(link => {
        if (link.href === window.location.href) {
            link.style.backgroundColor = "#2c3e50";
        }
    });
});