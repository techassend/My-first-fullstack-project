
// ======================================
// TECHVAULT ADMIN DASHBOARD
// ======================================

// FORMAT NAIRA
function formatPrice(price) {
    return new Intl.NumberFormat("en-NG", {
        style: "currency",
        currency: "NGN",
        maximumFractionDigits: 0
    }).format(price);
}


// LOAD ALL ORDERS
async function loadOrders() {

    const container = document.getElementById("orders-container");

    try {

        const response = await fetch("/api/orders");

        if (!response.ok) {
            throw new Error("Unable to load orders");
        }

        const data = await response.json();

        const orders = data.orders || [];

        // UPDATE DASHBOARD STATISTICS
        document.getElementById("total-orders").textContent =
            orders.length;

        const revenue = orders.reduce(
            (sum, order) => sum + Number(order.total || 0), 0
        );

        document.getElementById("total-revenue").textContent =
            formatPrice(revenue);

        const pending = orders.filter(
            order => order.status === "Pending"
        ).length;

        document.getElementById("pending-orders").textContent =
            pending;

        const completed = orders.filter(
            order => order.status === "Delivered"
        ).length;

        document.getElementById("completed-orders").textContent =
            completed;


        // DISPLAY ORDERS
        if (orders.length === 0) {
            container.textContent = "No orders have been placed yet.";
            return;
        }

        container.innerHTML = "";

        orders.forEach(order => {

            const card = document.createElement("div");
            card.className = "admin-order-card";

            const heading = document.createElement("h3");
            heading.textContent = `Order #${order.order_id}`;

            const customer = document.createElement("p");
            customer.textContent =
                `Customer: ${order.customer.name}`;

            const amount = document.createElement("p");
            amount.textContent =
                `Total: ${formatPrice(order.total)}`;

            const status = document.createElement("p");
            status.textContent = `Status: ${order.status}`;

            const date = document.createElement("p");
            date.textContent = `Date: ${order.created_at}`;

            card.append(heading, customer, amount, status, date);

            const productsHeading = document.createElement("h4");
            productsHeading.textContent = "Products";

            card.appendChild(productsHeading);

            order.items.forEach(item => {
                const product = document.createElement("p");
                product.textContent =
                    `${item.name} × ${item.quantity}`;
                card.appendChild(product);
            });

            container.appendChild(card);

        });

    } catch (error) {

        console.error(error);

        container.textContent =
            "Unable to load orders. Please check your Flask server.";

    }
}


// START DASHBOARD
document.addEventListener("DOMContentLoaded", loadOrders);
