// Search page: show a spinner while waiting and block double clicks,
// so only one request goes to Open Library per search (their limit is about 1 request per second).
document.querySelectorAll(".search-form").forEach(form => {
  form.addEventListener("submit", () => {
    const btn = form.querySelector("button[type=submit]");
    btn.disabled = true;
    const spinner = btn.querySelector(".spinner-border");
    const label = btn.querySelector(".btn-label");
    if (spinner) spinner.classList.remove("d-none");
    if (label) label.textContent = " Searching…";
  });
});

// Re-enable the button if the user comes back with the browser's Back button
window.addEventListener("pageshow", () => {
  document.querySelectorAll(".search-form button[type=submit]").forEach(btn => {
    btn.disabled = false;
    const spinner = btn.querySelector(".spinner-border");
    const label = btn.querySelector(".btn-label");
    if (spinner) spinner.classList.add("d-none");
    if (label) label.innerHTML = '<i class="bi bi-search"></i> Search';
  });
});
