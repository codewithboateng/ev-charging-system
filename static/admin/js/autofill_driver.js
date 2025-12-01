(function () {
  document.addEventListener("DOMContentLoaded", function () {
    const vehicleField = document.getElementById("id_vehicle");
    const driverField = document.getElementById("id_driver");

    if (!vehicleField || !driverField) return;

    vehicleField.addEventListener("change", function () {
      const vehicleId = this.value;
      if (!vehicleId) return;

      const url = window.location.pathname + `get-driver/${vehicleId}/`;

      fetch(url)
        .then((response) => response.json())
        .then((data) => {
          if (data.driver_id) {
            driverField.value = data.driver_id;
          }
        });
    });
  });
})();
