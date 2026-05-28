/**
 * Навигация, подгрузка слотов записи, закрытие offcanvas по клику на якорь.
 */
(function () {
  "use strict";

  const barberSelect = document.getElementById("id_barber");
  const slotSelect = document.getElementById("id_time_slot");
  const slotsUrlTemplate = document.body.dataset.slotsUrl;

  // Закрыть мобильное меню при переходе по якорю
  document.querySelectorAll("#mobileNav .nav-link").forEach((link) => {
    link.addEventListener("click", () => {
      const offcanvas = document.getElementById("mobileNav");
      if (offcanvas && window.bootstrap) {
        const instance = bootstrap.Offcanvas.getInstance(offcanvas);
        if (instance) instance.hide();
      }
    });
  });

  // Подгрузка свободных слотов
  if (barberSelect && slotSelect && slotsUrlTemplate) {
    barberSelect.addEventListener("change", function () {
      const barberId = this.value;
      if (!barberId) {
        slotSelect.innerHTML = '<option value="">Сначала выберите мастера</option>';
        return;
      }
      slotSelect.innerHTML = '<option value="">Загрузка...</option>';
      const url = slotsUrlTemplate.replace(/\/0\/?$/, `/${barberId}/`);
      fetch(url)
        .then((r) => {
          if (!r.ok) throw new Error("network");
          return r.json();
        })
        .then((slots) => {
          slotSelect.innerHTML = '<option value="">Выберите дату и время</option>';
          slots.forEach((s) => {
            const opt = document.createElement("option");
            opt.value = s.id;
            opt.textContent = s.label;
            slotSelect.appendChild(opt);
          });
        })
        .catch(() => {
          window.location.href = "?barber=" + barberId + "#booking";
        });
    });

    // При загрузке с ?barber= — триггер подгрузки слотов
    if (barberSelect.value) {
      barberSelect.dispatchEvent(new Event("change"));
    }
  }
})();
