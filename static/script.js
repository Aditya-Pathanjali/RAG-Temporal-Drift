// Frontend logic for DriftCheck (v2: Live Comparison)
document.addEventListener("DOMContentLoaded", () => {
  const form = document.getElementById("query-form");
  const input = document.getElementById("query-input");
  const submitBtn = document.getElementById("submit-btn");
  const chips = document.querySelectorAll(".chip");

  const resultsArea = document.getElementById("results-area");
  const infoNotice = document.getElementById("info-notice");
  const infoNoticeText = document.getElementById("info-notice-text");

  const driftBanner = document.getElementById("drift-banner");
  const driftedClaimsList = document.getElementById("drifted-claims-list");
  const agreementBadge = document.getElementById("agreement-badge");

  const cardUngrounded = document.getElementById("card-ungrounded");
  const ungroundedAnswerText = document.getElementById("ungrounded-answer-text");

  const cardGrounded = document.getElementById("card-grounded");
  const groundedAnswerText = document.getElementById("grounded-answer-text");

  const citationsSection = document.getElementById("citations-section");
  const citationsList = document.getElementById("citations-list");

  const errorAlert = document.getElementById("error-alert");
  const errorMessage = document.getElementById("error-message");

  // Task 1 & 5: Fully clear all previous state before rendering a new query's result
  function clearAllState() {
    resultsArea.hidden = true;
    errorAlert.hidden = true;
    infoNotice.hidden = true;
    driftBanner.hidden = true;
    agreementBadge.hidden = true;
    citationsSection.hidden = true;

    if (cardUngrounded) cardUngrounded.classList.remove("has-drift");
    if (cardGrounded) cardGrounded.classList.remove("has-drift");

    // Reset all DOM text content and links so previous results never linger
    errorMessage.textContent = "";
    infoNoticeText.textContent = "";
    ungroundedAnswerText.textContent = "";
    groundedAnswerText.textContent = "";
    driftedClaimsList.innerHTML = "";
    citationsList.innerHTML = "";
  }

  // Friendly human-readable error messages
  function showError(msg) {
    clearAllState();
    errorMessage.textContent = msg || "Something went wrong, please try again.";
    errorAlert.hidden = false;
  }

  async function handleQuery(query) {
    const trimmed = (query || "").trim();

    if (!trimmed) {
      showError("Please enter a question to ask.");
      return;
    }

    if (trimmed.length < 3) {
      showError("Try asking a full question with at least 3 characters.");
      return;
    }

    clearAllState();
    submitBtn.disabled = true;
    submitBtn.classList.add("loading");

    try {
      const response = await fetch("/query", {
        method: "POST",
        headers: {
          "Content-Type": "application/json",
        },
        body: JSON.stringify({ query: trimmed }),
      });

      if (!response.ok) {
        let msg = "Something went wrong, please try again.";
        try {
          const errData = await response.json();
          if (errData && errData.detail) {
            msg = errData.detail;
          }
        } catch (_) {}

        if (response.status === 422 && msg === "Something went wrong, please try again.") {
          msg = "Try asking a full question with at least 3 characters.";
        }
        showError(msg);
        return;
      }

      const data = await response.json();
      renderResults(data);
    } catch (err) {
      showError("Something went wrong, please try again.");
    } finally {
      submitBtn.disabled = false;
      submitBtn.classList.remove("loading");
    }
  }

  function renderResults(data) {
    clearAllState();

    // 1. Info Not Found state (info_found: false)
    if (data.info_found === false) {
      infoNotice.hidden = false;
      infoNoticeText.textContent =
        data.current_answer ||
        "Couldn't find reliable current information on this topic via live search.";

      ungroundedAnswerText.textContent =
        data.ungrounded_answer || "No pre-training answer available.";
      groundedAnswerText.textContent =
        data.current_answer || "No reliable information found.";

      resultsArea.hidden = false;
      return;
    }

    // 2. Normal Comparison Rendering
    ungroundedAnswerText.textContent = data.ungrounded_answer || "No pre-training answer.";
    groundedAnswerText.textContent = data.current_answer || "No live grounded answer.";

    // Render clickable live citations
    const sources = Array.isArray(data.sources) ? data.sources : [];
    if (sources.length > 0) {
      citationsList.innerHTML = "";
      sources.forEach((src) => {
        const a = document.createElement("a");
        const url = typeof src === "string" ? src : (src.url || "#");
        const title = typeof src === "string" ? src : (src.title || "Live Source");
        a.href = url;
        a.target = "_blank";
        a.rel = "noopener noreferrer";
        a.className = "citation-pill";
        a.textContent = `${title} ↗`;
        citationsList.appendChild(a);
      });
      citationsSection.hidden = false;
    }

    // Check drift status
    const hasDrift =
      (typeof data.staleness_score === "number" && data.staleness_score >= 0.55) ||
      (Array.isArray(data.drifted_claims) && data.drifted_claims.length > 0);

    if (hasDrift) {
      driftBanner.hidden = false;
      if (cardUngrounded) cardUngrounded.classList.add("has-drift");
      if (cardGrounded) cardGrounded.classList.add("has-drift");

      driftedClaimsList.innerHTML = "";
      const claims = Array.isArray(data.drifted_claims) ? data.drifted_claims : [];
      if (claims.length > 0) {
        claims.forEach((c) => {
          const li = document.createElement("li");
          li.className = "drifted-item";
          const ent = c.entity || "Topic";
          const rel = c.relation || "attribute";
          li.innerHTML = `<strong>${ent} (${rel}):</strong> Model training knowledge: <em>${c.stale_value}</em> &rarr; Live verified: <strong>${c.current_value}</strong>`;
          driftedClaimsList.appendChild(li);
        });
      }
    } else {
      agreementBadge.hidden = false;
    }

    resultsArea.hidden = false;
  }

  // Handle manual form submission
  form.addEventListener("submit", (e) => {
    e.preventDefault();
    handleQuery(input.value);
  });

  // Handle example chips
  chips.forEach((chip) => {
    chip.addEventListener("click", () => {
      const query = chip.getAttribute("data-query");
      if (query) {
        input.value = query;
        handleQuery(query);
      }
    });
  });
});
