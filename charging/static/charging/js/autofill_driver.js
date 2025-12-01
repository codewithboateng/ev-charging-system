(function () {
  document.addEventListener("DOMContentLoaded", function () {
    const vehicleField = document.getElementById("id_vehicle");
    const driverField = document.getElementById("id_driver");

    if (!vehicleField || !driverField) return;

    vehicleField.addEventListener("change", function () {
      const vehicleId = this.value;
      if (!vehicleId) {
        driverField.value = "";
        return;
      }

      // Hard-coded admin URL that matches our get_urls()
      const url = `/admin/charging/chargingsession/get-driver/${vehicleId}/`;

      fetch(url, {
        headers: {
          "X-Requested-With": "XMLHttpRequest",
        },
      })
        .then((response) => {
          if (!response.ok) {
            console.error("Failed to fetch driver", response.status);
            return null;
          }
          return response.json();
        })
        .then((data) => {
          if (!data) return;
          if (data.driver_id) {
            driverField.value = data.driver_id.toString();
          } else {
            driverField.value = "";
          }
        })
        .catch((err) => console.error("Error fetching driver:", err));
    });
  });
})();
