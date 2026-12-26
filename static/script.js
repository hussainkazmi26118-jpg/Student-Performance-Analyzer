const form = document.getElementById("prediction-form");
const message = document.getElementById("form-message");
const button = document.getElementById("predict-button");

function addOptions(select, values) {
  select.innerHTML = '<option value="">Select an option</option>';
  values.forEach(value => {
    const option = document.createElement("option");
    option.value = value;
    option.textContent = value.replace(/\b\w/g, char => char.toUpperCase());
    select.appendChild(option);
  });
}

async function loadModelInfo() {
  try {
    const response = await fetch("/api/model-info");
    if (!response.ok) throw new Error("Could not load model information.");
    const info = await response.json();

    document.getElementById("mae").textContent = Number(info.evaluation.MAE).toFixed(2);
    document.getElementById("rmse").textContent = Number(info.evaluation.RMSE).toFixed(2);
    document.getElementById("r2").textContent = Number(info.evaluation.R2_Score).toFixed(4);

    Object.entries(info.categories).forEach(([feature, values]) => {
      const select = form.querySelector(`[name="${CSS.escape(feature)}"]`);
      if (select) addOptions(select, values);
    });
  } catch (error) {
    message.textContent = error.message + " Make sure the Flask server is running.";
  }
}

form.addEventListener("submit", async event => {
  event.preventDefault();
  message.textContent = "";
  button.disabled = true;
  button.innerHTML = "Calculating…";

  const payload = {};
  new FormData(form).forEach((value, key) => payload[key] = value);

  try {
    const response = await fetch("/api/predict", {
      method: "POST",
      headers: {"Content-Type": "application/json"},
      body: JSON.stringify(payload)
    });
    const result = await response.json();
    if (!response.ok) throw new Error(result.error || "Prediction failed.");

    const score = Number(result.predicted_math_score);
    document.getElementById("result-title").textContent = "Prediction complete";
    document.getElementById("result-description").textContent =
      "The trained model has estimated the student's math score.";
    document.getElementById("predicted-score").textContent = score.toFixed(2);
    document.getElementById("score-fill").style.width = `${score}%`;
    document.getElementById("result-category").textContent = result.category;
  } catch (error) {
    message.textContent = error.message;
  } finally {
    button.disabled = false;
    button.innerHTML = 'Generate prediction <span>→</span>';
  }
});

form.addEventListener("reset", () => {
  message.textContent = "";
  document.getElementById("result-title").textContent = "Your result will appear here";
  document.getElementById("result-description").textContent =
    "Complete the form to estimate the student's math score.";
  document.getElementById("predicted-score").textContent = "—";
  document.getElementById("score-fill").style.width = "0%";
  document.getElementById("result-category").textContent = "Awaiting input";
});

loadModelInfo();
