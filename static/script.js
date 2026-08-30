const form = document.getElementById("delivery-form");
const deliveriesDiv = document.getElementById("deliveries");


form.addEventListener("submit", async function(event) {

    event.preventDefault();

    const delivery = {
        customer_name: document.getElementById("customer_name").value.trim(),
        customer_phone: document.getElementById("customer_phone").value.trim(),
        address: document.getElementById("address").value.trim(),
        item: document.getElementById("item").value.trim()
    };

    try {

        const response = await fetch("/deliveries", {
            method: "POST",
            headers: {
                "Content-Type": "application/json"
            },
            body: JSON.stringify(delivery)
        });

        const result = await response.json();

        alert(result.message);

        if (response.ok) {
            form.reset();
            await loadDeliveries();
        }

    } catch (error) {

        alert("Could not connect to the server.");

        console.error(error);
    }
});


async function loadDeliveries() {

    try {

        const response = await fetch(
            "/deliveries?time=" + Date.now()
        );

        const result = await response.json();

        deliveriesDiv.innerHTML = "";

        result.deliveries.forEach(function(delivery) {

            const deliveryElement = document.createElement("div");

            deliveryElement.className = "delivery";

            deliveryElement.innerHTML = `
                <p><strong>Delivery #${delivery.id}</strong></p>

                <p>
                    Customer:
                    ${delivery.customer_name}
                </p>

                <p>
                    Phone:
                    ${delivery.customer_phone}
                </p>

                <p>
                    Address:
                    ${delivery.address}
                </p>

                <p>
                    Item:
                    ${delivery.item}
                </p>

                <p class="status">
                    Status:
                    ${delivery.status}
                </p>

                <p>
                    Rider ID:
                    ${delivery.rider_id ?? "Not assigned"}
                </p>
            `;

            deliveriesDiv.appendChild(deliveryElement);
        });

    } catch (error) {

        deliveriesDiv.innerHTML =
            "<p>Could not load deliveries.</p>";

        console.error(error);
    }
}


async function assignRider() {

    const deliveryId =
        document.getElementById("assign-delivery-id").value;

    const riderId =
        document.getElementById("rider-id").value;

    if (!deliveryId) {
        alert("Please enter a delivery ID.");
        return;
    }

    try {

        const response = await fetch(
            `/deliveries/${deliveryId}/assign`,
            {
                method: "PUT",
                headers: {
                    "Content-Type": "application/json"
                },
                body: JSON.stringify({
                    rider_id: Number(riderId)
                })
            }
        );

        const result = await response.json();

        alert(result.message);

        if (response.ok) {
            await loadDeliveries();
        }

    } catch (error) {

        alert("Could not connect to the server.");

        console.error(error);
    }
}


async function updateStatus(status) {

    const deliveryId =
        document.getElementById("status-delivery-id").value;

    if (!deliveryId) {
        alert("Please enter a delivery ID.");
        return;
    }

    try {

        const response = await fetch(
            `/deliveries/${deliveryId}/status`,
            {
                method: "PUT",
                headers: {
                    "Content-Type": "application/json"
                },
                body: JSON.stringify({
                    status: status
                })
            }
        );

        const result = await response.json();

        alert(result.message);

        if (response.ok) {
            await loadDeliveries();
        }

    } catch (error) {

        alert("Could not connect to the server.");

        console.error(error);
    }
}


async function refreshDeliveries() {

    const button = document.getElementById("refresh-button");

    button.textContent = "Refreshing...";
    button.disabled = true;

    await loadDeliveries();

    button.textContent = "Refresh";
    button.disabled = false;
}


loadDeliveries();