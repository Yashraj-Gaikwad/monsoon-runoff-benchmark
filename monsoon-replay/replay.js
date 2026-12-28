"use strict";

const samples = eventData.samples;
const svg = document.getElementById("hydrograph");
const slider = document.getElementById("sample");
const playButton = document.getElementById("play");
const peakIndex = samples.reduce((peak, sample, index) => sample[1] > samples[peak][1] ? index : peak, 0);
const formatNumber = new Intl.NumberFormat("en-IN", { maximumFractionDigits: 2 });
const lastIndex = samples.length - 1;
let selected = peakIndex;
let timer = null;
let cursor;
let dot;
let chart;

function timeLabel(timestamp) {
  const [date, time] = timestamp.split("T");
  const dateLabel = new Intl.DateTimeFormat("en-GB", { day: "numeric", month: "short", timeZone: "UTC" })
    .format(new Date(date + "T00:00Z"));
  return dateLabel + " · " + time;
}

function svgNode(tag, attributes, label) {
  const node = document.createElementNS("http://www.w3.org/2000/svg", tag);
  for (const [name, value] of Object.entries(attributes)) node.setAttribute(name, value);
  if (label !== undefined) node.textContent = label;
  svg.append(node);
  return node;
}

function drawChart() {
  const { width, height } = svg.getBoundingClientRect();
  if (!width || !height) return;
  const left = 45;
  const top = 24;
  const right = width - 12;
  const bottom = height - 30;
  const tick = Math.ceil(samples[peakIndex][1] / 400) * 100;
  const x = (index) => left + index / lastIndex * (right - left);
  const y = (value) => bottom - value / (4 * tick) * (bottom - top);
  chart = { left, right, top, bottom, x, y };
  svg.setAttribute("viewBox", "0 0 " + width + " " + height);
  svg.replaceChildren();
  svgNode("text", { x: left, y: 13, class: "axis" }, "m³/s");
  for (let value = 0; value <= 4 * tick; value += tick) {
    svgNode("line", { x1: left, y1: y(value), x2: right, y2: y(value), class: "gridline" });
    svgNode("text", { x: left - 8, y: y(value) + 4, class: "axis", "text-anchor": "end" }, formatNumber.format(value));
  }
  const labels = width < 500 ? [0, 96, lastIndex] : [0, 48, 96, 144, lastIndex];
  for (const index of labels) {
    const anchor = index === 0 ? "start" : index === lastIndex ? "end" : "middle";
    svgNode("text", { x: x(index), y: bottom + 23, class: "axis", "text-anchor": anchor }, timeLabel(samples[index][0]));
  }
  const points = samples.map((sample, index) => x(index) + "," + y(sample[1])).join(" ");
  const area = left + "," + bottom + " " + points + " " + right + "," + bottom;
  svgNode("polygon", { points: area, fill: "#e4eee6" });
  svgNode("polyline", { points, fill: "none", stroke: "#21665e", "stroke-width": 2.3, "stroke-linejoin": "round" });
  cursor = svgNode("line", { class: "active-line", y1: top, y2: bottom });
  dot = svgNode("circle", { class: "active-dot", r: 4.5 });
  showSample(selected);
}

function showSample(index) {
  selected = index;
  const [timestamp, value] = samples[index];
  const label = timeLabel(timestamp);
  slider.value = index;
  slider.setAttribute("aria-valuetext", label + ", " + formatNumber.format(value) + " cubic metres per second");
  document.getElementById("discharge").value = formatNumber.format(value);
  document.getElementById("time").textContent = label;
  if (!chart) return;
  const position = chart.x(index);
  cursor.setAttribute("x1", position);
  cursor.setAttribute("x2", position);
  dot.setAttribute("cx", position);
  dot.setAttribute("cy", chart.y(value));
}

function pause() {
  clearInterval(timer);
  timer = null;
  playButton.textContent = "Play";
}

slider.max = lastIndex;
slider.addEventListener("input", () => {
  pause();
  showSample(Number(slider.value));
});
document.getElementById("peak").addEventListener("click", () => {
  pause();
  showSample(peakIndex);
});
playButton.addEventListener("click", () => {
  if (timer !== null) {
    pause();
    return;
  }
  if (selected === lastIndex) showSample(0);
  playButton.textContent = "Pause";
  timer = setInterval(() => {
    showSample(selected + 1);
    if (selected === lastIndex) pause();
  }, 85);
});
svg.addEventListener("click", (event) => {
  if (!chart) return;
  const position = event.clientX - svg.getBoundingClientRect().left;
  const fraction = (position - chart.left) / (chart.right - chart.left);
  pause();
  showSample(Math.min(lastIndex, Math.max(0, Math.round(fraction * lastIndex))));
});

document.getElementById("peak-value").textContent = formatNumber.format(samples[peakIndex][1]);
document.getElementById("peak-time").textContent = timeLabel(samples[peakIndex][0]);
showSample(peakIndex);
new ResizeObserver(drawChart).observe(svg);
