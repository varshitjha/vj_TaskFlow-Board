        const root = document.documentElement;
        const themeToggle = document.getElementById("themeToggle");

        function updateSelectStyles(isDark) {
            const selects = document.querySelectorAll("select");
            selects.forEach(function (sel) {
                if (isDark) {
                    sel.style.backgroundColor = "#1a1714";
                    sel.style.color = "#f0ebe0";
                } else {
                    sel.style.backgroundColor = "#ffffff";
                    sel.style.color = "#1a1714";
                }
            });
        }

        function toggleTheme() {
            const nextTheme = root.getAttribute("data-theme") === "dark" ? "light" : "dark";
            root.setAttribute("data-theme", nextTheme);
            localStorage.setItem("taskflow-theme", nextTheme);
            updateSelectStyles(nextTheme === "dark");
        }

        if (themeToggle) {
            themeToggle.addEventListener("click", toggleTheme);
        }

        const searchInput = document.querySelector('input[name="q"]');
        if (searchInput) {
            searchInput.addEventListener("input", function () {
                const form = searchInput.form;
                window.clearTimeout(window.searchTimer);
                window.searchTimer = window.setTimeout(function () {
                    form.submit();
                }, 300);
            });
        }

        window.addEventListener("DOMContentLoaded", function () {
            const savedTheme = localStorage.getItem("taskflow-theme");
            const isDark = savedTheme === "dark";
            root.setAttribute("data-theme", isDark ? "dark" : "light");
            updateSelectStyles(isDark);
        });
