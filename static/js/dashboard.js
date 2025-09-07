// static/js/dashboard.js
const appMenuItems = document.querySelectorAll(".app-menu li");
const submenu = document.getElementById("submenu");
const mainContent = document.getElementById("main-content");
const userMenuBtn = document.getElementById("user-menu-btn");
const userMenu = document.getElementById("user-menu");

const submenusData = {
    accounting: ["دفتر کل", "تسویه حساب‌ها", "گزارش‌ها"],
    treasury: ["واریز و برداشت", "گردش وجوه"],
    warehouse: ["انبار کالا", "موجودی"],
    purchase: ["درخواست خرید", "سفارشات"],
    sales: ["فاکتور فروش", "صورت وضعیت"],
    hr: ["حقوق پرسنل", "مرخصی‌ها"],
    users: ["مدیریت کاربران", "سطوح دسترسی"]
};

appMenuItems.forEach(item => {
    item.addEventListener("click", () => {
        const app = item.getAttribute("data-app");
        submenu.innerHTML = "";
        submenusData[app].forEach(sub => {
            const li = document.createElement("li");
            li.textContent = sub;
            li.addEventListener("click", () => {
                mainContent.innerHTML = `<h2>${sub}</h2><p>فرم یا محتوای ${sub} اینجا نمایش داده می‌شود.</p>`;
            });
            submenu.appendChild(li);
        });
    });
});

// کار با منوی کاربر
userMenuBtn.addEventListener("click", () => {
    userMenu.classList.toggle("hidden");
});
