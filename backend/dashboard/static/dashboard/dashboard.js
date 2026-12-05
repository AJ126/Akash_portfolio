const messageDialog = document.getElementById("message-dialog");

const messageSearch = document.getElementById("message-search");

if (messageSearch) {
  const rows = document.querySelectorAll(".inbox-message-table tbody tr[data-message-search-date]");
  const noResults = document.getElementById("message-search-no-results");

  messageSearch.addEventListener("input", () => {
    const query = messageSearch.value.trim().toLowerCase();
    let visibleRows = 0;

    rows.forEach((row) => {
      const searchableText = `${row.textContent} ${row.dataset.messageSearchDate}`.toLowerCase();
      const matches = searchableText.includes(query);
      row.hidden = !matches;
      if (matches) visibleRows += 1;
    });

    noResults.hidden = visibleRows > 0;
  });
}

if (messageDialog) {
  const closeButton = messageDialog.querySelector(".message-dialog-close");
  const messageFields = {
    name: messageDialog.querySelector("#dialog-message-name"),
    subject: messageDialog.querySelector("#dialog-message-subject"),
    email: messageDialog.querySelector("#dialog-message-email"),
    content: messageDialog.querySelector("#dialog-message-content"),
  };

  document.querySelectorAll(".message-view-button").forEach((button) => {
    button.addEventListener("click", () => {
      messageFields.name.textContent = button.dataset.messageName;
      messageFields.subject.textContent = button.dataset.messageSubject;
      messageFields.email.textContent = button.dataset.messageEmail;
      messageFields.content.textContent = button.dataset.messageContent;
      messageDialog.showModal();
    });
  });

  closeButton.addEventListener("click", () => messageDialog.close());
}
