/**
 * static/js/result.js
 * Renders the Chart.js pie chart, animates progress bars, gauge,
 * and handles sentence tooltip interactions.
 */

(function () {
  "use strict";

  // ── Wait for DOM ─────────────────────────────────────────────────────────
  document.addEventListener("DOMContentLoaded", () => {

    // ── 1. Pie Chart ─────────────────────────────────────────────────────
    const ctx = document.getElementById("pieChart");
    if (ctx) {
      new Chart(ctx, {
        type: "doughnut",
        data: {
          labels: ["AI Generated", "Human Written"],
          datasets: [{
            data: [AI_PROB, HUMAN_PROB],
            backgroundColor: [
              "rgba(255,77,109,0.85)",
              "rgba(74,222,128,0.85)",
            ],
            borderColor: [
              "rgba(255,77,109,1)",
              "rgba(74,222,128,1)",
            ],
            borderWidth: 2,
            hoverOffset: 8,
          }],
        },
        options: {
          responsive: true,
          maintainAspectRatio: true,
          cutout: "68%",
          plugins: {
            legend: {
              position: "bottom",
              labels: {
                color: "#94a3b8",
                font: { family: "'Space Grotesk', sans-serif", size: 12 },
                padding: 16,
                usePointStyle: true,
                pointStyle: "circle",
              },
            },
            tooltip: {
              backgroundColor: "rgba(7,11,20,0.9)",
              borderColor: "rgba(255,255,255,0.1)",
              borderWidth: 1,
              titleColor: "#f0f4ff",
              bodyColor: "#94a3b8",
              padding: 12,
              callbacks: {
                label: (ctx) => `  ${ctx.label}: ${ctx.parsed.toFixed(1)}%`,
              },
            },
          },
          animation: {
            animateRotate: true,
            duration: 1000,
            easing: "easeInOutQuart",
          },
        },
      });
    }

    // ── 2. Animate progress bars ──────────────────────────────────────────
    setTimeout(() => {
      document.querySelectorAll(".progress-glass-fill").forEach((bar) => {
        const target = bar.dataset.target || "0";
        bar.style.width = target + "%";
      });
    }, 300);

    // ── 3. Ring chart animation (reset then animate) ───────────────────
    // The SVG stroke-dashoffset is already set by Jinja;
    // animate from full offset → final value
    ["aiRingFill", "humanRingFill"].forEach((id) => {
      const el = document.getElementById(id);
      if (!el) return;
      const target = parseFloat(el.getAttribute("stroke-dashoffset"));
      el.style.transition = "none";
      el.setAttribute("stroke-dashoffset", "314");
      requestAnimationFrame(() => {
        requestAnimationFrame(() => {
          el.style.transition = "stroke-dashoffset 1.2s ease";
          el.setAttribute("stroke-dashoffset", target);
        });
      });
    });

    // ── 4. Gauge animate ─────────────────────────────────────────────────
    const gaugeFill   = document.getElementById("gaugeFill");
    const gaugeNeedle = document.getElementById("gaugeNeedle");
    if (gaugeFill && gaugeNeedle) {
      // Start at 0, animate to target
      gaugeFill.style.width   = "0%";
      gaugeNeedle.style.left  = "0%";
      setTimeout(() => {
        gaugeFill.style.width  = AI_PROB + "%";
        gaugeNeedle.style.left = AI_PROB + "%";
      }, 400);
    }

    // ── 5. Sentence tooltips ─────────────────────────────────────────────
    const tooltip = document.getElementById("sentTooltip");
    const sentSpans = document.querySelectorAll(".sent-span");

    sentSpans.forEach((span) => {
      span.addEventListener("mouseenter", (e) => {
        if (!tooltip) return;
        const ai   = span.dataset.ai;
        const human= span.dataset.human;
        const conf = span.dataset.conf;
        const label= span.classList.contains("ai-sent") ? "🤖 AI Generated" : "✅ Human Written";
        tooltip.innerHTML = `
          <strong>${label}</strong><br>
          AI: <span style="color:#ff4d6d">${ai}%</span> &nbsp;
          Human: <span style="color:#4ade80">${human}%</span><br>
          Confidence: <em>${conf}</em>
        `;
        tooltip.style.display = "block";
        positionTooltip(e);
      });

      span.addEventListener("mousemove", positionTooltip);

      span.addEventListener("mouseleave", () => {
        if (tooltip) tooltip.style.display = "none";
      });
    });

    function positionTooltip(e) {
      if (!tooltip) return;
      const gap = 14;
      let x = e.clientX + gap;
      let y = e.clientY + gap;
      // Keep within viewport
      if (x + 230 > window.innerWidth) x = e.clientX - 230 - gap;
      if (y + 80  > window.innerHeight) y = e.clientY - 80 - gap;
      tooltip.style.left = x + "px";
      tooltip.style.top  = y + "px";
    }

    // ── 6. Text preview toggle ────────────────────────────────────────────
    const toggleBtn  = document.getElementById("togglePreview");
    const previewBox = document.getElementById("textPreview");
    if (toggleBtn && previewBox) {
      toggleBtn.addEventListener("click", () => {
        const hidden = previewBox.style.display === "none";
        previewBox.style.display = hidden ? "block" : "none";
        toggleBtn.textContent    = hidden ? "Hide" : "Show";
      });
    }

    // ── 7. Staggered card animations ─────────────────────────────────────
    const cards = document.querySelectorAll(".animate-in");
    cards.forEach((card, i) => {
      const delay = parseFloat(card.style.animationDelay) || (i * 0.1);
      card.style.animationDelay = delay + "s";
    });

  });

})();
