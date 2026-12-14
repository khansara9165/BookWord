// My Books page: status filter, live counts and a confirmation before removing a book.
document.addEventListener("DOMContentLoaded", () => {
  const filter = document.getElementById("statusFilter");
  if (!filter) return;                       // list is empty

  const entries = Array.from(document.querySelectorAll(".entry"));
  const buttons = Array.from(filter.querySelectorAll("button[data-status]"));
  const emptyMsg = document.getElementById("emptyFilter");

  // Show how many books have each status
  buttons.forEach(btn => {
    const status = btn.dataset.status;
    const n = status === "all" ? entries.length
                               : entries.filter(e => e.dataset.status === status).length;
    btn.querySelector("[data-count]").textContent = n;
  });

  function applyFilter(status) {
    let visible = 0;
    entries.forEach(entry => {
      const show = status === "all" || entry.dataset.status === status;
      entry.classList.toggle("d-none", !show);
      if (show) visible++;
    });
    buttons.forEach(b => {
      const on = b.dataset.status === status;
      b.classList.toggle("active", on);
      b.setAttribute("aria-pressed", on);
    });
    emptyMsg.classList.toggle("d-none", visible > 0);
  }

  buttons.forEach(btn => btn.addEventListener("click", () => applyFilter(btn.dataset.status)));

  // Allow links like /my-books#reading from the Home page to open pre-filtered
  const fromHash = buttons.find(b =>
    b.dataset.status.toLowerCase().replace(/ /g, "-") === location.hash.slice(1));
  applyFilter(fromHash ? fromHash.dataset.status : "all");

  // Briefly highlight a book that was just saved or edited (#entry-5)
  const target = location.hash.startsWith("#entry-") && document.querySelector(location.hash);
  if (target) {
    target.classList.add("highlight");
    target.scrollIntoView({ behavior: "smooth", block: "center" });
    setTimeout(() => target.classList.remove("highlight"), 2500);
  }

  // Ask before removing a book
  document.querySelectorAll(".delete-form").forEach(form => {
    form.addEventListener("submit", e => {
      const title = form.closest(".entry").querySelector(".book-title").textContent;
      if (!confirm(`Remove “${title}” from your list?`)) e.preventDefault();
    });
  });
});
