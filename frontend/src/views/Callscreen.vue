<template>
    <div class="call-screen">
        <!-- Continuous Flash Alert -->
        <transition name="fade">
            <div
                v-if="alertMessage"
                class="alert-banner"
                :class="{ 'red-text': alertIsRed }"
                :style="{ backgroundColor: alertColor }"
            >
                <span class="alert-text">{{ alertMessage }}</span>
            </div>
        </transition>

        <!-- Caller Info -->
        <div class="call-info">
            <p class="call-duration">{{ formattedTime }}</p>
            <h3 class="caller-name">{{ callerName }}</h3>
            <h2 class="phone-number">{{ phoneNumber }}</h2>

            <div class="status-container">
                <div v-if="sessionId" class="debug-badge success">
                    <span class="dot">🟢</span> AI Connected
                </div>
                <div v-else class="debug-badge error">
                    <span class="dot">🔴</span> Connecting...
                </div>

                <div
                    class="debug-badge risk"
                    :class="{ safe: threshold < 0.5, danger: threshold >= 0.5 }"
                >
                    Scam Score: {{ (threshold * 100).toFixed(0) }}%
                </div>
            </div>
        </div>

        <!-- Call Options -->
        <div class="call-options">
            <button class="option-btn">
                <img src="@/assets/dialpad.png" alt="Keypad" />
            </button>

            <!-- Mic Button -->
            <button
                class="option-btn"
                :class="{ 'disabled-btn': micDisabled }"
                @click="toggleMic"
            >
                <img
                    src="@/assets/mic.png"
                    alt="Mic"
                    :class="{ disabled: micDisabled }"
                />
            </button>

            <button class="option-btn">
                <img src="@/assets/volume.png" alt="Speaker" />
            </button>

            <button
                class="option-btn"
                :class="{ active: botEnabled, 'bot-disabled': !botEnabled }"
                @click="toggleBot"
            >
                <img src="@/assets/robot.png" alt="Bot" />
            </button>

            <button class="option-btn">
                <img src="@/assets/dots.png" alt="Menu" />
            </button>
        </div>

        <!-- End Call -->
        <div class="end-call">
            <button class="end-btn" @click="goToHome">
                <img src="@/assets/hangcall.png" alt="End Call" />
            </button>
        </div>
    </div>
</template>

<script setup>
import { ref, computed, watch, onMounted, onBeforeUnmount } from "vue";
import { useRoute, useRouter } from "vue-router";

const router = useRouter();
const route = useRoute();

// --- Audio Setup ---
const callIndex = parseInt(route.query.index || "0"); // Get the index passed from incoming call

// Map indices to your file paths (Ensure these exist in public/audio/)
const audioFiles = [
    "/audio/recording0.mp3", // Corresponds to Receive Call 1
    "/audio/recording1.mp3", // Corresponds to Receive Call 2
    "/audio/recording2.mp3", // Corresponds to Receive Call 3
];

let currentAudio = null;

function playCallAudio() {
    const filePath = audioFiles[callIndex];
    if (filePath) {
        currentAudio = new Audio(filePath);
        currentAudio.play().catch((error) => {
            console.warn("Audio autoplay blocked or file not found:", error);
        });

        // Optional: If you want the call to auto-end when audio finishes
        currentAudio.onended = () => goToHome();
    }
}

function stopCallAudio() {
    if (currentAudio) {
        currentAudio.pause();
        currentAudio.currentTime = 0; // Reset to start
        currentAudio = null;
    }
}
// --- 🎵 End Audio Setup ---

//  Timer
const seconds = ref(0);
let timer = null;
onMounted(() => {
    timer = setInterval(() => seconds.value++, 1000);
    startBackendProcessing(); // Start AI Backend
    playCallAudio(); // <--- Start Audio when screen loads
});

onBeforeUnmount(() => {
    clearInterval(timer);
    stopCallAudio(); // <--- Stop Audio when leaving screen
});

const formattedTime = computed(() => {
    const m = String(Math.floor(seconds.value / 60)).padStart(2, "0");
    const s = String(seconds.value % 60).padStart(2, "0");
    return `${m}:${s}`;
});

//  Caller Info
const callerName = ref(route.query.name || "Unknown Caller");
const phoneNumber = ref(route.query.number || "+91 1234567890");

// Settings
const botEnabled = ref(JSON.parse(localStorage.getItem("aiDetection")) ?? true);

const autoMicOffEnabled = ref(
    JSON.parse(localStorage.getItem("options"))?.find(
        (o) => o.label === "Turn off mic (5 sec)",
    )?.enabled ?? true,
);

const otpMaskEnabled = ref(
    JSON.parse(localStorage.getItem("options"))?.find(
        (o) => o.label === "Mask incoming OTP",
    )?.enabled ?? true,
);

const screensharingEnabled = ref(
    JSON.parse(localStorage.getItem("options"))?.find(
        (o) => o.label === "Disable screen sharing",
    )?.enabled ?? true,
);

const alertFavContactsEnabled = ref(
    JSON.parse(localStorage.getItem("options"))?.find(
        (o) => o.label === "Alert Favourite Contacts",
    )?.enabled ?? true,
);

const alertBankAuthoritiesEnabled = ref(
    JSON.parse(localStorage.getItem("options"))?.find(
        (o) => o.label === "Alert Bank Authorities",
    )?.enabled ?? true,
);

const freezeBankAppsEnabled = ref(
    JSON.parse(localStorage.getItem("options"))?.find(
        (o) => o.label === "Freeze Bank apps",
    )?.enabled ?? true,
);

const alertRBIEnabled = ref(
    JSON.parse(localStorage.getItem("options"))?.find(
        (o) => o.label === "Alert RBI",
    )?.enabled ?? true,
);

const alertCyberCellEnabled = ref(
    JSON.parse(localStorage.getItem("options"))?.find(
        (o) => o.label === "Alert Cyber Cell",
    )?.enabled ?? true,
);

const registerFIREnabled = ref(
    JSON.parse(localStorage.getItem("options"))?.find(
        (o) => o.label === "Register FIR",
    )?.enabled ?? true,
);

// 🎙️ Mic State
const micDisabled = ref(false);
const userToggledMic = ref(false);
let micAutoTimeoutId = null;
let micAutoActive = false;
let micTriggeredOnce = false;

// ⚠️ Alert System
const alertMessage = ref("");
const alertColor = ref("");
const alertIsRed = ref(false);
let alertActive = null; // continuous flashing control

// --- 🚀 BACKEND INTEGRATION START ---

// 1. Define Session ID (This fixes the "missing value" error)
const sessionId = ref(null);
const threshold = ref(0.0); // Start at 0.0

// 2. Trigger Processing on Call Start
async function startBackendProcessing() {
    try {
        console.log("🚀 Starting Audio Processing for ID:", callIndex);
        const response = await fetch(
            "http://127.0.0.1:5000/trigger_processing",
            {
                method: "POST",
                headers: { "Content-Type": "application/json" },
                body: JSON.stringify({ audio_id: callIndex }),
            },
        );

        const data = await response.json();
        if (data.session_id) {
            sessionId.value = data.session_id;
            console.log("✅ Session Created:", sessionId.value);
        }
    } catch (error) {
        console.error("❌ Failed to start backend:", error);
    }
}

function isRedishHex(color) {
    if (!color || typeof color !== "string") return false;
    const c = color.trim();
    if (!c.startsWith("#")) return c.toLowerCase().includes("red");

    let h = c.slice(1);
    if (h.length === 3)
        h = h
            .split("")
            .map((s) => s + s)
            .join("");
    if (h.length !== 6) return false;

    const num = parseInt(h, 16);
    const r = (num >> 16) & 255;
    const g = (num >> 8) & 255;
    const b = num & 255;

    const rf = r / 255;
    const gf = g / 255;
    const bf = b / 255;
    const max = Math.max(rf, gf, bf);
    const min = Math.min(rf, gf, bf);
    let hDeg = 0;
    let s = 0;
    const l = (max + min) / 2;

    if (max !== min) {
        const d = max - min;
        s = l > 0.5 ? d / (2 - max - min) : d / (max + min);
        switch (max) {
            case rf:
                hDeg = ((gf - bf) / d) * 60;
                if (gf < bf) hDeg += 360;
                break;
            case gf:
                hDeg = ((bf - rf) / d + 2) * 60;
                break;
            case bf:
                hDeg = ((rf - gf) / d + 4) * 60;
                break;
        }
    }
    hDeg = (hDeg + 360) % 360;

    const isRedHue = hDeg <= 20 || hDeg >= 340;
    const hasEnoughSat = s > 0.25;
    const notTooLight = l < 0.92;

    return isRedHue && hasEnoughSat && notTooLight;
}

function showAlert(message, color, persistent = false) {
    const singleShowMessages = [
        "🎙️ Mic Enabled",
        "🔇 Mic Disabled",
        "🤖 Scam Shield Enabled",
        "🤖 Scam Shield Disabled",
    ];

    const isSingleShow = singleShowMessages.some((msg) =>
        message.includes(msg),
    );

    const allowRepeatMessages = ["🎙️ Mic is disabled to prevent OTP sharing"];
    if (
        alertMessage.value &&
        alertMessage.value.includes(message) &&
        !allowRepeatMessages.some((msg) => message.includes(msg))
    ) {
        return;
    }

    if (alertMessage.value && color === alertColor.value) {
        alertMessage.value += "\n" + message;
    } else {
        alertMessage.value = message;
        alertColor.value = color;
        alertIsRed.value = isRedishHex(color);
    }

    clearInterval(alertActive);

    // 🔁 Continuous flash only for normal alerts
    if (!isSingleShow) {
        alertActive = setInterval(() => {
            const text = document.querySelector(".alert-banner span");
            if (text)
                text.style.opacity = text.style.opacity === "1" ? "0.3" : "1";
        }, 900);
    } else {
        const text = document.querySelector(".alert-banner span");
        if (text) text.style.opacity = "1";
    }

    // 🕒 Auto fade-out timing
    clearTimeout(showAlert.timeoutId);
    showAlert.timeoutId = setTimeout(
        () => {
            fadeOutAlert();
        },
        isSingleShow ? 900 : 7000,
    );

    // 📳 Vibration only for non-single alerts
    if (!isSingleShow) triggerVibration(message);
}

function fadeOutAlert() {
    const banner = document.querySelector(".alert-banner");
    if (banner) {
        banner.style.transition = "opacity 1s ease";
        banner.style.opacity = "0";
        setTimeout(() => {
            clearAlert();
            banner.style.opacity = "1";
        }, 100);
    } else {
        clearAlert();
    }
}

function clearAlert() {
    clearInterval(alertActive);
    alertMessage.value = "";
    alertIsRed.value = false;
}

//  Sync settings across tabs
window.addEventListener("storage", (e) => {
    if (e.key === "aiDetection") {
        botEnabled.value = JSON.parse(e.newValue);
    }

    if (e.key === "options") {
        const options = JSON.parse(e.newValue);
        const micOption = options?.find(
            (o) => o.label === "Turn off mic (5 sec)",
        );
        const otpOption = options?.find((o) => o.label === "Mask incoming OTP");
        const screensharingOption = options?.find(
            (o) => o.label === "Disable screen sharing",
        );
        const favOption = options?.find(
            (o) => o.label === "Alert Favourite Contacts",
        );
        const bankOption = options?.find(
            (o) => o.label === "Alert Bank Authorities",
        );
        const freezeOption = options?.find(
            (o) => o.label === "Freeze Bank apps",
        );
        const rbiOption = options?.find((o) => o.label === "Alert RBI");
        const cyberOption = options?.find(
            (o) => o.label === "Alert Cyber Cell",
        );
        const firOption = options?.find((o) => o.label === "Register FIR");

        autoMicOffEnabled.value = micOption?.enabled ?? true;
        otpMaskEnabled.value = otpOption?.enabled ?? true;
        screensharingEnabled.value = screensharingOption?.enabled ?? true;
        alertFavContactsEnabled.value = favOption?.enabled ?? true;
        alertBankAuthoritiesEnabled.value = bankOption?.enabled ?? true;
        freezeBankAppsEnabled.value = freezeOption?.enabled ?? true;
        alertRBIEnabled.value = rbiOption?.enabled ?? true;
        alertCyberCellEnabled.value = cyberOption?.enabled ?? true;
        registerFIREnabled.value = firOption?.enabled ?? true;
    }
});

let lastAlertMessage = "";
let lastThreshold = null;

// --------------------------Simulate AI detection(FOR DEVELOPER USE)------------------------//

// function getThreshold() {
//   // Simulate AI detection
//   threshold.value = 0.59;
//   checkThreshold();
// }

// --------------------------Simulate AI detection(FOR DEVELOPER USE)------------------------//
//Here the threshold values will constantly switch between the testValues
// function getThreshold() {
//   // Predefined simulation thresholds
//   const testValues = [0.29, 0.39,0.49, 0.59, 0.69, 0.79, 0.89, 0.99];

//   // Find current index and move to next
//   const currentIndex = testValues.indexOf(threshold.value);
//   const nextIndex = (currentIndex + 1) % testValues.length;

//   threshold.value = testValues[nextIndex];
//   checkThreshold();
// }

// --------------------------Simulate AI detection(FOR DEVELOPER USE)------------------------//
// const patternIndex = ref(0);
// const thresholdPatterns = {
//   0: [0.19, 0.29, 0.49, 0.29, 0.59,0.29,0.29,0.9],          // Recording 1
//   1: [0.0, 0.29, 0.4, 0.29,0.70,0.80,0.90],          // Recording 2
//   2: [0]     // Recording 3
// };
// function getThreshold() {
//   const pattern = thresholdPatterns[callIndex];

//   // Set value
//   threshold.value = pattern[patternIndex.value];

//   // Move to next value
//   patternIndex.value = (patternIndex.value + 1) % pattern.length;

//   checkThreshold();
// }

async function getThreshold() {
    // Wait for session ID and make sure Bot is ON
    if (!sessionId.value || !botEnabled.value) return;

    try {
        const response = await fetch(
            `http://127.0.0.1:5000/status/${sessionId.value}`,
        );
        const data = await response.json();

        if (data.probability !== undefined) {
            threshold.value = data.probability;
            checkThreshold(); // Update UI
        }
    } catch (err) {
        console.error("Error polling status:", err);
    }
}

const flashedZones = new Set();

function getZone(th) {
    if (th >= 0.5 && th < 0.6) return "Z3";
    if (th >= 0.6 && th < 0.7) return "Z4";
    if (th >= 0.7 && th < 0.8) return "Z5";
    if (th >= 0.8 && th < 0.9) return "Z6";
    if (th >= 0.9 && th < 1.0) return "Z7";
    return null;
}

function checkThreshold() {
    if (!botEnabled.value) return;

    const zone = getZone(threshold.value);

    // If zone already fired, skip entire section
    if (zone && flashedZones.has(zone)) {
        return;
    }

    // Mark this zone as flashed
    if (zone) flashedZones.add(zone);

    const msgs = [];
    const colors = [];

    // Scam warnings
    if (threshold.value >= 0.3 && threshold.value < 0.4) {
        msgs.push("⚠️ Caller is likely a scammer");
        colors.push("#e0bb16");
    } else if (threshold.value >= 0.4 && threshold.value < 0.5) {
        msgs.push("🚨 Caller is highly a scammer");
        colors.push("#ffbe3b");
    }

    // Mic auto off
    if (
        autoMicOffEnabled.value &&
        threshold.value === 0.29 &&
        !micDisabled.value &&
        !userToggledMic.value &&
        !micAutoActive &&
        !micTriggeredOnce
    ) {
        micDisabled.value = true;
        micAutoActive = true;
        micTriggeredOnce = true;

        showAlert("🎙️ Mic is disabled to prevent OTP sharing", "#ff4d4d");

        micAutoTimeoutId = setTimeout(() => {
            micDisabled.value = false;
            micAutoActive = false;
            micTriggeredOnce = false;
            showAlert("🎙️ Mic Enabled", "#d4edda", true);
        }, 4500);
    }

    // Threshold 0.5 - 0.6
    if (threshold.value >= 0.5 && threshold.value < 0.6) {
        msgs.push("🚨 Caller is highly a scammer");
        colors.push("#ffeb3b");

        if (otpMaskEnabled.value) {
            showAutoDismissPopup("Are you sure you want to mask OTP?").then(
                (confirmed) => {
                    if (confirmed) showAlert("🔒 OTPs are masked", "#f2c111");
                    else showAlert("❌ OTP will not be masked", "#f2c111");
                },
            );
        }

        if (screensharingEnabled.value) {
            showAlert("📴 Screen sharing disabled", "#f2c111");
        }
    }

    // 0.6 - 0.7
    if (
        alertFavContactsEnabled.value &&
        threshold.value >= 0.6 &&
        threshold.value < 0.7
    ) {
        showAutoDismissPopup("📱Continue alerting favourite contacts?").then(
            (confirmed) => {
                if (confirmed)
                    showAlert("📱 Favourite contacts alerted!", "#f4b183");
                else
                    showAlert(
                        "❌ Favourite contacts will not be alerted",
                        "#f4b183",
                    );
            },
        );
    }

    // 0.7 - 0.8
    if (threshold.value >= 0.7 && threshold.value < 0.8) {
        if (alertBankAuthoritiesEnabled.value) {
            showAutoDismissPopup("🏦Continue to alert bank authorities?").then(
                (confirmed) => {
                    if (confirmed)
                        showAlert("🏦 Bank authorities alerted", "#f4b183");
                    else
                        showAlert(
                            "❌ Bank authorities will not be alerted",
                            "#f4b183",
                        );
                },
            );
        }

        if (freezeBankAppsEnabled.value) {
            msgs.push("🔒 Banking apps secured");
            colors.push("#f4b183");
        }

        if (alertFavContactsEnabled.value) {
            msgs.push("📱 Favourite contacts alerted!");
        }
    }

    // 0.8 - 0.9
    if (
        threshold.value >= 0.8 &&
        threshold.value < 0.9 &&
        alertRBIEnabled.value
    ) {
        msgs.push("📡 Request for tracking is sent");
    }

    // 0.9 - 1.0
    if (threshold.value >= 0.9 && threshold.value < 1.0) {
        if (alertCyberCellEnabled.value) {
            showAutoDismissPopup("👮 Proceed to alert cyber crime?").then(
                (confirmed) => {
                    if (confirmed)
                        showAlert("👮 Cyber Crime Cell alerted", "#ff4d4d");
                    else
                        showAlert(
                            "❌ Cyber Crime Cell will not be alerted",
                            "#ff4d4d",
                        );
                },
            );
        }

        if (registerFIREnabled.value) {
            msgs.push("📜 Automated FIR is registered");
        }

        if (alertRBIEnabled.value) {
            msgs.push("📡 Request for tracking is sent");
        }
    }

    // Build consolidated message
    const newMsg = msgs.join("\n");
    const newColor = colors[colors.length - 1] || "#ff4d4d";

    // Trigger alert ONLY if message changed or threshold changed
    if (newMsg !== lastAlertMessage) {
        lastAlertMessage = newMsg;
        lastThreshold = threshold.value;

        if (newMsg) showAlert(newMsg, newColor);
    }
}

function showAutoDismissPopup(message, yesText = "Yes", noText = "No") {
    return new Promise((resolve) => {
        const popup = document.createElement("div");
        popup.className = "alert-popup-overlay";
        popup.innerHTML = `
      <div class="alert-popup">
        <p>${message}</p>
        <div class="alert-popup-buttons">
          <button id="popupYes">${yesText}</button>
          <button id="popupNo">${noText}</button>
        </div>
      </div>
    `;
        document.body.appendChild(popup);

        const yesBtn = document.getElementById("popupYes");
        const noBtn = document.getElementById("popupNo");

        let responded = false;

        yesBtn.onclick = () => {
            responded = true;
            popup.remove();
            resolve(true);
        };

        noBtn.onclick = () => {
            responded = true;
            popup.remove();
            resolve(false);
        };

        // Auto dismiss after 3 sec if no user action
        setTimeout(() => {
            if (!responded) {
                popup.remove();
                resolve(false);
            }
        }, 3000);
    });
}

// User toggles mic
function toggleMic() {
    // cancel auto timer if user toggles manually
    if (micAutoTimeoutId) {
        clearTimeout(micAutoTimeoutId);
        micAutoTimeoutId = null;
        micAutoActive = false;
    }

    micDisabled.value = !micDisabled.value;
    userToggledMic.value = true;

    if (micDisabled.value) {
        showAlert("🔇 Mic Disabled", "#b80b0b");
    } else {
        showAlert("🎙️ Mic Enabled", "#d4edda");
    }
}

//  Toggle Bot
async function toggleBot() {
    botEnabled.value = !botEnabled.value;
    localStorage.setItem("aiDetection", JSON.stringify(botEnabled.value));
    clearAlert();

    // Show status on screen
    if (botEnabled.value) showAlert("🤖 Scam Shield Enabled", "#d4edda");
    else showAlert("🤖 Scam Shield Disabled", "#b80b0b");

    ////////---------------- TO BE COMPLETED-----------///////
    // // 🔁 Send status to backend
    // try {
    //   await fetch("http://127.0.0.1:5000/update_ai_detection", {
    //     method: "POST",
    //     headers: {
    //       "Content-Type": "application/json",
    //     },
    //     body: JSON.stringify({
    //       ai_detection: botEnabled.value, // true or false
    //     }),
    //   });
    //   console.log("✅ AI detection state sent to backend:", botEnabled.value);
    // } catch (err) {
    //   console.error("❌ Failed to send AI detection state:", err);
    // }
}

//  Periodic check
let flagInterval = null;
onMounted(() => {
    flagInterval = setInterval(getThreshold, 15000);
});
onBeforeUnmount(() => {
    clearInterval(flagInterval);
    clearAlert();
});

// Lifecycle Hooks

// onMounted(() => {
//   timer = setInterval(() => seconds.value++, 1000);

//   playCallAudio();          // 1. Start Audio
//   startBackendProcessing(); // 2. Start AI Backend

//   flagInterval = setInterval(getThreshold, 2000); // 3. Poll every 2s
// });

// onBeforeUnmount(() => {
//   clearInterval(timer);
//   clearInterval(flagInterval);
//   stopCallAudio();
// });

function triggerVibration(message) {
    const excluded = [
        "🎙️ Mic Enabled",
        "🔇 Mic Disabled",
        "🤖 Scam Shield Enabled",
        "🤖 Scam Shield Disabled",
    ];
    if (excluded.some((ex) => message.includes(ex))) return;

    const existing = document.querySelector(".floating-vibration");
    if (existing) existing.remove();

    // Create floating emoji
    const vib = document.createElement("div");
    vib.textContent = "📳";
    vib.classList.add("floating-vibration");
    document.body.appendChild(vib);

    // Remove it after 3 seconds
    setTimeout(() => vib.remove(), 3000);
}

//  End Call
function goToHome() {
    flashedZones.clear();
    stopCallAudio();

    // Call backend to force stop
    fetch("http://localhost:5000/shutdown", { method: "POST" }).catch((err) =>
        console.log("Server stopped"),
    );

    router.push("/");
}
</script>

<style>
.call-screen {
    background: #fff;
    border-radius: 28px;
    display: flex;
    flex-direction: column;
    justify-content: space-between;
    align-items: center;
    padding: 40px 0;
    font-family: system-ui, sans-serif;
    position: relative;
    height: 80vh;
    overflow: hidden;
}

/* ⚠️ Continuous Flash Alert */
.alert-banner {
    position: absolute;
    top: 300px;
    width: 85%;
    text-align: center;
    font-weight: 600;
    padding: 12px;
    border-radius: 12px;
    transition: opacity 1s ease;
    z-index: 10;
    opacity: 1;
}

/* When the banner background is red-ish, force white text for readability */
.alert-banner.red-text {
    color: #ffffff;
}

/* Caller Info */
.call-info {
    text-align: center;
}
.call-duration {
    font-size: 16px;
    color: #444;
}
.caller-name {
    font-size: 22px;
    color: #666;
}
.phone-number {
    font-size: 28px;
    margin-top: 8px;
}

/* Buttons */
.call-options {
    display: flex;
    justify-content: space-around;
    width: 85%;
    position: absolute;
    bottom: 150px;
}
.option-btn {
    width: 60px;
    height: 60px;
    border-radius: 50%;
    border: none;
    background: #f5f5f5;
    cursor: pointer;
    transition: all 0.2s ease;
    display: flex;
    align-items: center;
    justify-content: center;
}
.option-btn img {
    width: 30px;
    height: 30px;
}
.option-btn:hover {
    background: #e8e8e8;
    transform: scale(1.1);
}
.option-btn:active {
    transform: scale(0.9);
}

/* Disabled mic icon flashes red */
.option-btn img.disabled {
    filter: grayscale(1) brightness(0.5) sepia(1) hue-rotate(-50deg) saturate(5);
    animation: flashRed 1s infinite;
}
@keyframes flashRed {
    20%,
    100% {
        filter: brightness(0) invert(0) sepia(1) hue-rotate(-50deg) saturate(8);
    }
    50% {
        filter: brightness(0.8) sepia(1) hue-rotate(-30deg) saturate(2);
    }
}

/* Active bot */
.option-btn.active {
    background: #f5f5f5;
    transform: scale(1.1);
}
.option-btn.active img {
    filter: none;
}

.option-btn.bot-disabled {
    background: #b80b0b;
    transform: scale(1.05);
}
.option-btn.bot-disabled img {
    filter: brightness(0) invert(1);
}

/* End Call */
.end-call {
    position: absolute;
    bottom: 65px;
}
.end-btn {
    width: 64px;
    height: 64px;
    border-radius: 50%;
    border: none;
    cursor: pointer;
    display: flex;
    align-items: center;
    justify-content: center;
}
.end-btn img {
    width: 85px;
    height: 85px;
}

/* Fade Transition */
.fade-enter-active,
.fade-leave-active {
    transition: opacity 0.3s;
}
.fade-enter-from,
.fade-leave-to {
    opacity: 0;
}

/* Disabled mic state but still clickable */
.disabled-btn {
    background: #b80b0b !important;
    cursor: pointer !important;
    opacity: 0.8;
    pointer-events: auto !important;
    transition: all 0.2s ease-in-out;
}
.disabled-btn:hover {
    background: #b80b0b;
    transform: scale(1.05);
}
.alert-banner span {
    transition: opacity 0.4s ease;
    display: inline-block;
}
.alert-text {
    white-space: pre-line; /* allows line breaks from \n */
    transition: opacity 0.4s ease;
    display: inline-block;
}

.vibration-icon {
    display: inline-block;
    margin-left: 6px;
    animation: vibrate 0.3s linear infinite;
}

@keyframes vibrate {
    0%,
    100% {
        transform: translate(0, 0);
    }
    25% {
        transform: translate(2px, -2px);
    }
    50% {
        transform: translate(-2px, 2px);
    }
    75% {
        transform: translate(2px, 2px);
    }
}
.floating-vibration {
    position: fixed;
    top: 500px; /* distance from top */
    left: 50%;
    transform: translateX(-50%);
    font-size: 40px;
    animation:
        vibrate-float 0.3s linear infinite,
        fadeOut 3s ease forwards;
    z-index: 9999;
}

@keyframes vibrate-float {
    0% {
        transform: translateX(-50%) translate(0, 0);
    }
    25% {
        transform: translateX(-50%) translate(2px, -2px);
    }
    50% {
        transform: translateX(-50%) translate(-2px, 2px);
    }
    75% {
        transform: translateX(-50%) translate(2px, 2px);
    }
    100% {
        transform: translateX(-50%) translate(0, 0);
    }
}

@keyframes fadeOut {
    0% {
        opacity: 1;
    }
    80% {
        opacity: 1;
    }
    100% {
        opacity: 0;
    }
}

.alert-popup-overlay {
    position: fixed;
    top: 0;
    left: 0;
    width: 100%;
    height: 100%;
    background: rgba(0, 0, 0, 0.45);
    display: flex;
    justify-content: center;
    align-items: center;
    z-index: 9999;
}

.alert-popup {
    background: #fff;
    border-radius: 12px;
    padding: 20px 28px;
    text-align: center;
    width: 300px;
    box-shadow: 0 8px 20px rgba(0, 0, 0, 0.2);
    font-family: system-ui, sans-serif;
}

.alert-popup p {
    font-size: 17px;
    font-weight: 500;
    margin-bottom: 16px;
}

.alert-popup-buttons {
    display: flex;
    justify-content: space-around;
}

.alert-popup button {
    background: #007bff;
    color: white;
    border: none;
    padding: 8px 16px;
    border-radius: 6px;
    cursor: pointer;
    font-size: 14px;
    transition: background 0.2s;
}

.alert-popup button:hover {
    background: #0056b3;
}

#popupNo {
    background: #b80b0b;
}

#popupNo:hover {
    background: #b80b0b;
}

.status-container {
    margin-top: 15px;
    display: flex;
    flex-direction: column;
    gap: 8px;
    align-items: center;
}

.debug-badge {
    font-size: 12px;
    padding: 4px 12px;
    border-radius: 12px;
    font-weight: 600;
    display: flex;
    align-items: center;
    gap: 6px;
    box-shadow: 0 2px 4px rgba(0, 0, 0, 0.1);
}

.debug-badge.success {
    background-color: #d4edda;
    color: #155724;
}
.debug-badge.error {
    background-color: #f8d7da;
    color: #721c24;
}

.debug-badge.risk {
    font-size: 14px;
    border: 1px solid #ccc;
}
.debug-badge.risk.safe {
    background-color: #e6fffa;
    color: #2c7a7b;
    border-color: #81e6d9;
}
.debug-badge.risk.danger {
    background-color: #fff5f5;
    color: #c53030;
    border-color: #fc8181;
}

.dot {
    font-size: 8px;
}
</style>
