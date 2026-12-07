
// ======================================
// TECHVAULT SHOPPING CART
// ======================================

// LOAD SAVED CART
let cart = [];

try {
    cart = JSON.parse(localStorage.getItem("techvaultCart")) || [];
} catch (error) {
    cart = [];
}

// STORE PRODUCTS
let products = [];

// CURRENT STORE CURRENCY
let selectedCurrency = "NGN";

// EXCHANGE RATES (NGN IS THE BASE CURRENCY)
let exchangeRates = {
    NGN: 1
};

// ======================================
// CURRENCY FORMATTING
// ======================================

const formatPrice = (price) => {

    const rate = exchangeRates[selectedCurrency] || 1;

    const convertedPrice = Number(price) * rate;

    const locales = {
        NGN: "en-NG",
        USD: "en-US",
        GBP: "en-GB"
    };

    return new Intl.NumberFormat(
        locales[selectedCurrency] || "en-NG",
        {
            style: "currency",
            currency: selectedCurrency,
            maximumFractionDigits: 2
        }
    ).format(convertedPrice);
};

// ======================================
// LOAD CURRENCY SETTINGS AND EXCHANGE RATES
// ======================================


async function loadCurrencySettings() {

    try {

        const settingsResponse = await fetch("/api/admin/settings");

        if (!settingsResponse.ok) {
            throw new Error("Could not load store settings.");
        }

        const settings = await settingsResponse.json();

        const currency = String(settings.currency || "NGN").toUpperCase();

        // Validate currency code format
        if (!/^[A-Z]{3}$/.test(currency)) {
            throw new Error("Invalid currency code.");
        }

        // NGN is the base currency
        if (currency === "NGN") {
            selectedCurrency = "NGN";
            exchangeRates = { NGN: 1 };
            return;
        }

        // Retrieve all available exchange rates
        const ratesResponse = await fetch(
            "https://open.er-api.com/v6/latest/NGN"
        );

        if (!ratesResponse.ok) {
            throw new Error("Could not retrieve exchange rates.");
        }

        const ratesData = await ratesResponse.json();

        if (
            ratesData.result !== "success" ||
            !ratesData.rates ||
            !Number.isFinite(Number(ratesData.rates[currency])) ||
            Number(ratesData.rates[currency]) <= 0
        ) {
            throw new Error("Selected currency is not supported.");
        }

        // Store all available rates
        exchangeRates = {
            ...ratesData.rates,
            NGN: 1
        };

        selectedCurrency = currency;

        console.log("Selected currency:", selectedCurrency);

    } catch (error) {

        console.error("Currency loading error:", error);

        selectedCurrency = "NGN";

        exchangeRates = { NGN: 1 };

        console.warn("Using NGN as fallback currency.");

    }
}


// ======================================
// SAVE CART
// ======================================

function saveCart() {

    localStorage.setItem(
        "techvaultCart",
        JSON.stringify(cart)
    );

}

// ======================================
// UPDATE CART COUNTER
// ======================================

function updateCartCount() {

    const counter = document.getElementById("cart-count");

    if (counter) {

        counter.textContent = cart.reduce(
            (total, item) => total + Number(item.quantity),
            0
        );

    }

}

// ======================================
// CALCULATE CART TOTAL
// ======================================

function calculateTotal() {

    return cart.reduce(
        (total, item) =>
            total + Number(item.price) * Number(item.quantity),
        0
    );

}

// ======================================
// LOAD PRODUCTS
// ======================================

async function loadProducts() {

    const productList = document.getElementById("product-list");

    if (!productList) return;

    try {

        const response = await fetch("/api/products");

        if (!response.ok) {
            throw new Error("Unable to fetch products.");
        }

        products = await response.json();

        productList.innerHTML = "";

        products.forEach(product => {

            const card = document.createElement("div");

            card.className = "product-card";

            card.innerHTML = `
                <img src="${product.image}" alt="${product.name}">

                <h3>${product.name}</h3>

                <p>${formatPrice(product.price)}</p>

                <button type="button"
                    data-add-product="${product.id}">
                    Add to Cart
                </button>
            `;

            productList.appendChild(card);

        });

    } catch (error) {

        console.error(error);

        productList.innerHTML =
            "<p>Unable to load products. Please try again.</p>";

    }

}

// ======================================
// ADD TO CART
// ======================================

function addToCart(productId) {

    const product = products.find(
        item => item.id === Number(productId)
    );

    if (!product) {

        alert("Product not found. Please refresh the page.");

        return;

    }

    const existingItem = cart.find(
        item => item.id === product.id
    );

    if (existingItem) {

        existingItem.quantity++;

    } else {

        cart.push({

            id: product.id,

            name: product.name,

            // KEEP ORIGINAL NGN PRICE
            price: Number(product.price),

            image: product.image,

            quantity: 1

        });

    }

    saveCart();

    renderCart();

    updateCartCount();

}

// ======================================
// DISPLAY CART
// ======================================

function renderCart() {

    const cartItems = document.getElementById("cart-items");

    const totalElement = document.getElementById("cart-total");

    if (!cartItems) {

        updateCartCount();

        return;

    }

    cartItems.innerHTML = "";

    if (cart.length === 0) {

        cartItems.innerHTML = `
            <div class="empty-cart">

                <h3>Your cart is empty!</h3>

                <p>Explore our products and find something you love.</p>

                <a href="/" class="shop-btn">Start Shopping</a>

            </div>
        `;

    } else {

        cart.forEach(item => {

            const cartItem = document.createElement("div");

            cartItem.className = "cart-item";

            cartItem.innerHTML = `
                <img src="${item.image}" alt="${item.name}" width="70">

                <div class="cart-item-info">

                    <h3>${item.name}</h3>

                    <p>${formatPrice(item.price)}</p>

                    <div class="quantity-controls">

                        <button type="button"
                            data-action="decrease"
                            data-id="${item.id}">−</button>

                        <span>${item.quantity}</span>

                        <button type="button"
                            data-action="increase"
                            data-id="${item.id}">+</button>

                    </div>

                    <button type="button"
                        class="remove-item"
                        data-action="remove"
                        data-id="${item.id}">
                        Remove
                    </button>

                </div>
            `;

            cartItems.appendChild(cartItem);

        });

    }

    if (totalElement) {

        totalElement.textContent =
            "Total: " + formatPrice(calculateTotal());

    }

    updateCartCount();

}

// ======================================
// QUANTITY AND REMOVE BUTTONS
// ======================================

document.addEventListener("click", function(event) {

    const button = event.target.closest("[data-action]");

    if (!button) return;

    const id = Number(button.dataset.id);

    const action = button.dataset.action;

    const item = cart.find(
        product => product.id === id
    );

    if (!item) return;

    if (action === "increase") {

        item.quantity++;

    }

    if (action === "decrease") {

        item.quantity--;

        if (item.quantity <= 0) {

            cart = cart.filter(
                product => product.id !== id
            );

        }

    }

    if (action === "remove") {

        cart = cart.filter(
            product => product.id !== id
        );

    }

    saveCart();

    renderCart();

});

// ======================================
// PAGE INITIALIZATION
// ======================================

document.addEventListener("DOMContentLoaded", async function() {

    // CART PANEL
    const cartButton = document.getElementById("cart-button");

    const closeCart = document.getElementById("close-cart");

    const cartPanel = document.getElementById("cart-panel");

    if (cartButton && cartPanel) {

        cartButton.addEventListener("click", function() {

            cartPanel.classList.add("active");

        });

    }

    if (closeCart && cartPanel) {

        closeCart.addEventListener("click", function() {

            cartPanel.classList.remove("active");

        });

    }

    // ADD PRODUCTS
    document.addEventListener("click", function(event) {

        const button = event.target.closest("[data-add-product]");

        if (button) {

            addToCart(button.dataset.addProduct);

        }

    });

    // CHECKOUT NAVIGATION
    const checkoutButton =
        document.getElementById("checkout-button");

    if (checkoutButton) {

        checkoutButton.addEventListener("click", function() {

            if (cart.length === 0) {

                alert("Your cart is empty!");

                return;

            }

            window.location.href = "/checkout";

        });

    }

    // LOAD CURRENCY FIRST
    await loadCurrencySettings();

    // DISPLAY PRICES AFTER CURRENCY LOADS
    renderCart();

    updateCartCount();

    await loadProducts();

});
