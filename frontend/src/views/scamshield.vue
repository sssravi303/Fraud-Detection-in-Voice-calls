<template>
  <div class="phone">
    <!-- Header -->
    <div class="header">
      <button class="back-btn" @click="goBack">←</button>
      <h1>Scam Shield</h1>
    </div>

    <!-- Main content -->
    <div class="content">
      <!-- AI Detection Card -->
      <div class="card">
        <div class="card-header">
          <p class="title">Allow AI to detect<br />spam calls</p>
          <label class="switch">
            <input type="checkbox" v-model="aiDetection" />
            <span class="slider"></span>
          </label>
        </div>
        <p class="warning">⚠️ Phone will vibrate automatically</p>
        <p class="note">Note: works only on unknown numbers</p>
      </div>

      <!-- Options -->
      <transition-group name="fade" tag="div" class="option-card">
        <div
          v-for="(option, index) in options"
          :key="index"
          class="option-item"
          :class="{ dimmed: !aiDetection }"
        >
          <span>{{ option.label }}</span>
          <label class="switch">
            <input
              type="checkbox"
              v-model="option.enabled"
              :disabled="!aiDetection"
            />
            <span class="slider"></span>
          </label>
        </div>
      </transition-group>

      <button class="bank-btn" @click="openbankdetails">Official Bank info</button>
    </div>
  </div>
</template>

<script setup>
import { ref, watch, onMounted } from "vue";
import { useRouter } from "vue-router";

const router = useRouter();

// Default settings (for first time users)
const defaultOptions = [
  { label: "Turn off mic (5 sec)", enabled: true },
  { label: "Mask incoming OTP", enabled: true },
  { label: "Freeze Bank apps", enabled: true },
  { label: "Disable screen sharing", enabled: true },
  { label: "Alert Favourite Contacts", enabled: true },
  { label: "Alert Cyber Cell", enabled: true },
  { label: "Alert Bank Authorities", enabled: true },
  { label: "Register FIR", enabled: true },
  { label: "Alert RBI", enabled: true },
];

// Load saved settings (if any)
const aiDetection = ref(JSON.parse(localStorage.getItem("aiDetection")) ?? true);
const options = ref(
  JSON.parse(localStorage.getItem("options")) ?? defaultOptions
);

// Watchers — auto save whenever user toggles
watch(aiDetection, (newVal) => {
  localStorage.setItem("aiDetection", JSON.stringify(newVal));
});

watch(
  options,
  (newVal) => {
    localStorage.setItem("options", JSON.stringify(newVal));
  },
  { deep: true }
);

// Load settings on mount (ensure sync)
onMounted(() => {
  const savedAI = JSON.parse(localStorage.getItem("aiDetection"));
  const savedOptions = JSON.parse(localStorage.getItem("options"));
  if (savedAI !== null) aiDetection.value = savedAI;
  if (savedOptions) options.value = savedOptions;
});

function goBack() {
  router.push("/settings");
}

function openbankdetails() {
  router.push("/bankdetails");
}
</script>

<style scoped>
.phone {
  background: white;
  display: flex;
  flex-direction: column;
  overflow-y: auto;
  scrollbar-width: none;
}
.phone::-webkit-scrollbar {
  display: none;
}

.header {
  display: flex;
  align-items: center;
  padding: 15px 20px;
  gap: 10px;
  font-size: 1.4rem;
  font-weight: 600;
}
.back-btn {
  background: white;
  border: none;
  border-radius: 50%;
  width: 40px;
  height: 40px;
  font-size: 1.4rem;
  cursor: pointer;
  transition: 0.2s ease;
}
.back-btn:hover {
  background: rgb(230, 230, 230);
}

.content {
  padding: 0px 31px 15px 31px;
  display: flex;
  flex-direction: column;
  align-items: center;
}

/* Card */
.card {
  width: 100%;
  background: #fff;
  border: 1.5px solid #f0c0b0;
  border-radius: 12px;
  padding: 15px;
  margin-bottom: 20px;
  box-shadow: 0 3px 8px rgba(0, 0, 0, 0.1);
}
.card-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
}
.title {
  font-weight: 600;
  font-size: 1.1rem;
  margin: 0;
}
.warning {
  color: #e74c3c;
  font-size: 0.85rem;
  margin: 8px 0 2px;
}
.note {
  color: #e67e22;
  font-size: 0.8rem;
}

/* Options */
.option-card {
  width: 90%;
  background: #fff;
  border-radius: 12px;
  padding: 10px 15px;
  box-shadow: 0 3px 8px rgba(0, 0, 0, 0.08);
}
.option-item {
  display: flex;
  justify-content: space-between;
  align-items: center;
  padding: 8px 0;
  font-size: 0.95rem;
  border-bottom: 1px solid #eee;
}
.option-item:last-child {
  border-bottom: none;
}
.option-item:hover {
  background: #f7f7f7;
}

/* Dim when AI is off */
.dimmed {
  opacity: 0.5;
  pointer-events: none;
}

/* Switch */
.switch {
  position: relative;
  display: inline-block;
  width: 44px;
  height: 24px;
}
.switch input {
  opacity: 0;
  width: 0;
  height: 0;
}
.slider {
  position: absolute;
  cursor: pointer;
  top: 0;
  left: 0;
  right: 0;
  bottom: 0;
  background-color: #ccc;
  transition: 0.4s;
  border-radius: 24px;
}
.slider:before {
  position: absolute;
  content: "";
  height: 18px;
  width: 18px;
  left: 3px;
  bottom: 3px;
  background-color: white;
  transition: 0.4s;
  border-radius: 50%;
}
input:checked + .slider {
  background-color: #007aff;
}
input:checked + .slider:before {
  transform: translateX(20px);
}

/* Button */
.bank-btn {
  width: 80%;
  margin-top: 25px;
  padding: 10px;
  font-size: 1rem;
  border-radius: 8px;
  border: 2px solid #000;
  background: #fafafa;
  cursor: pointer;
  transition: all 0.3s ease;
}
.bank-btn:hover {
  background: #007aff;
  color: white;
  transform: scale(1.05);
}
</style>
