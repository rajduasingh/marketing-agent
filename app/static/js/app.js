document.addEventListener("DOMContentLoaded", () => {
  let currentJobId = null;
  let currentStoryboard = null;

  const campaignForm = document.getElementById("campaign-form");
  const btnGenerateBrief = document.getElementById("btn-generate-brief");
  const storyboardEditorPanel = document.getElementById("storyboard-editor-panel");
  const scenesContainer = document.getElementById("scenes-container");
  const btnTranslate = document.getElementById("btn-translate");
  const btnRender = document.getElementById("btn-render");

  const jobStatusText = document.getElementById("job-status-text");
  const playerContainer = document.getElementById("player-container");
  const placeholderText = document.getElementById("placeholder-text");
  const videoPlayer = document.getElementById("video-player");
  const downloadCenter = document.getElementById("download-center");
  const complianceText = document.getElementById("compliance-text");

  // Step Indicators
  const stepIndicators = {
    1: document.getElementById("step-1-indicator"),
    2: document.getElementById("step-2-indicator"),
    3: document.getElementById("step-3-indicator"),
    4: document.getElementById("step-4-indicator"),
    5: document.getElementById("step-5-indicator"),
  };

  function updateStepper(activeStep) {
    for (let s in stepIndicators) {
      if (s < activeStep) {
        stepIndicators[s].className = "step-item completed";
      } else if (s == activeStep) {
        stepIndicators[s].className = "step-item active";
      } else {
        stepIndicators[s].className = "step-item";
      }
    }
  }

  // 1. Generate Brief
  campaignForm.addEventListener("submit", async (e) => {
    e.preventDefault();
    btnGenerateBrief.disabled = true;
    btnGenerateBrief.innerText = "⏳ Generating Video Brief & Storyboard...";
    jobStatusText.innerText = "Processing prompt and searching company database...";

    const formData = new FormData();
    formData.append("prompt", document.getElementById("prompt").value || "Bayer Product Video");
    formData.append("product_name", document.getElementById("product_select").value);
    formData.append("category", document.getElementById("category").value);
    formData.append("duration_seconds", document.getElementById("duration").value);
    formData.append("aspect_ratio", document.getElementById("aspect_ratio").value);
    formData.append("language", document.getElementById("language").value);
    formData.append("tone", document.getElementById("tone").value);
    formData.append("enable_research", document.getElementById("enable_research").checked);

    const imageFile = document.getElementById("product_image").files[0];
    if (imageFile) {
      formData.append("image", imageFile);
    }

    try {
      const resp = await fetch("/api/generate", {
        method: "POST",
        body: formData
      });
      const data = await resp.json();

      if (data.status === "SUCCESS") {
        currentJobId = data.job_id;
        jobStatusText.innerText = `Brief Generated (Job ID: ${currentJobId})`;
        updateStepper(2);

        // Fetch Storyboard automatically
        await fetchStoryboard(currentJobId);
      } else {
        alert("Error generating brief: " + data.message);
      }
    } catch (err) {
      console.error(err);
      alert("Failed to submit campaign request.");
    } finally {
      btnGenerateBrief.disabled = false;
      btnGenerateBrief.innerText = "⚡ Generate Editable Video Brief";
    }
  });

  // 2. Fetch Storyboard
  async function fetchStoryboard(jobId) {
    jobStatusText.innerText = "Generating Scene-by-Scene Storyboard...";
    try {
      const resp = await fetch("/api/storyboard", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ job_id: jobId })
      });
      const data = await resp.json();

      if (data.status === "SUCCESS") {
        currentStoryboard = data.storyboard;
        renderStoryboardEditor(currentStoryboard);
        storyboardEditorPanel.style.display = "block";
        updateStepper(3);
        jobStatusText.innerText = "Storyboard ready for review and edit.";
        complianceText.innerText = `Mandatory Disclaimer: "${currentStoryboard.mandatory_disclaimer}"`;
      }
    } catch (err) {
      console.error(err);
    }
  }

  // 3. Render Storyboard Cards
  function renderStoryboardEditor(storyboard) {
    scenesContainer.innerHTML = "";
    storyboard.scenes.forEach((sc, idx) => {
      const card = document.createElement("div");
      card.className = "scene-card";
      card.innerHTML = `
        <div class="scene-header">
          <span>Scene ${sc.scene_number} (${sc.duration_seconds}s)</span>
          <span style="font-size: 0.8rem; color: var(--text-muted);">${sc.transition || 'Crossfade'}</span>
        </div>
        <div class="form-group">
          <label>Visual Direction</label>
          <input type="text" class="form-control visual-input" data-idx="${idx}" value="${sc.visual_prompt}">
        </div>
        <div class="form-group">
          <label>Voiceover Narration Script</label>
          <textarea class="form-control script-input" data-idx="${idx}" rows="2">${sc.narration_script}</textarea>
        </div>
        <div class="form-group">
          <label>On-Screen Text Headline</label>
          <input type="text" class="form-control overlay-input" data-idx="${idx}" value="${sc.text_overlay}">
        </div>
      `;
      scenesContainer.appendChild(card);
    });
  }

  // 4. Translate Script
  btnTranslate.addEventListener("click", async () => {
    if (!currentJobId) return;
    const targetLang = document.getElementById("language").value;
    btnTranslate.innerText = "⏳ Translating...";
    
    try {
      const resp = await fetch("/api/translate", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({
          job_id: currentJobId,
          target_language: targetLang
        })
      });
      const data = await resp.json();
      if (data.status === "SUCCESS") {
        currentStoryboard = data.translated_storyboard;
        renderStoryboardEditor(currentStoryboard);
        updateStepper(4);
        jobStatusText.innerText = `Translated to ${targetLang} successfully.`;
      }
    } catch (err) {
      console.error(err);
    } finally {
      btnTranslate.innerText = "🌐 Translate Script";
    }
  });

  // 5. Render Video
  btnRender.addEventListener("click", async () => {
    if (!currentJobId) return;

    // Collect edits from user inputs
    currentStoryboard.target_language = document.getElementById("language").value;
    document.querySelectorAll(".script-input").forEach(el => {
      const idx = el.getAttribute("data-idx");
      currentStoryboard.scenes[idx].narration_script = el.value;
    });
    document.querySelectorAll(".overlay-input").forEach(el => {
      const idx = el.getAttribute("data-idx");
      currentStoryboard.scenes[idx].text_overlay = el.value;
    });

    btnRender.disabled = true;
    btnRender.innerText = "🎥 Rendering Test MP4 Video...";
    jobStatusText.innerText = "Rendering video frames, audio TTS, captions, and transitions...";

    try {
      const resp = await fetch("/api/render", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({
          job_id: currentJobId,
          storyboard_data: currentStoryboard,
          aspect_ratio: document.getElementById("aspect_ratio").value
        })
      });
      const data = await resp.json();

      if (data.status === "SUCCESS") {
        updateStepper(5);
        jobStatusText.innerText = "Video rendering complete!";
        
        // Show video player
        placeholderText.style.display = "none";
        videoPlayer.style.display = "block";
        videoPlayer.src = data.download_urls.video;
        videoPlayer.play();

        // Download Links
        document.getElementById("dl-video").href = data.download_urls.video;
        document.getElementById("dl-script").href = data.download_urls.script;
        document.getElementById("dl-srt").href = data.download_urls.captions;
        document.getElementById("dl-manifest").href = data.download_urls.manifest;
        downloadCenter.style.display = "block";
      } else {
        alert("Rendering failed: " + data.message);
      }
    } catch (err) {
      console.error(err);
      alert("Error occurred during rendering.");
    } finally {
      btnRender.disabled = false;
      btnRender.innerText = "🎥 Render Test MP4 Video";
    }
  });
});
