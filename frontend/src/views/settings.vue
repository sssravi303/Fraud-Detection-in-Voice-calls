<template>
  <div class="settings-container">
    <!-- Header -->
    <div class="settings-header">
      <button class="back-btn" @click="goBack">←</button>
      <h1>Settings</h1>
    </div>

    <!-- Call Assist Section -->
    <div class="settings-section">
      <p class="section-title">Call Assist</p>

      <button class="setting-item" @click="openScamshield">
        <img src="@/assets/settingslogo.png" alt="Scam Shield" />
        <span>Scam Shield</span>
      </button>
    </div>

    <!-- General Section -->
    <div class="settings-section">
      <p class="section-title">General</p>

      <button class="setting-item" @click="openSetting('Display Options')">Display Options</button>
      <button class="setting-item" @click="openSetting('Calling Accounts')">Calling Accounts</button>
      <button class="setting-item" @click="openSetting('Accessibility')">Accessibility</button>
      <button class="setting-item" @click="openSetting('Option 4')">...</button>
      <button class="setting-item" @click="openSetting('Option 5')">...</button>
      <button class="setting-item" @click="openSetting('Option 6')">...</button>
    </div>
  </div>
</template>

<script setup>
import { useRouter } from "vue-router";
const router = useRouter();

function goBack() {
  router.push("/dialer");
}

function openScamshield() {
  router.push("/scamshield"); 
}
</script>

<style scoped>
.settings-container {
  width: 90%;
  margin: 0 auto;
  color: #000;
  font-family: 'Roboto', sans-serif;
  padding-top: 1.5rem;
  user-select: none;
}

/* Header */
.settings-header {
  display: flex;
  align-items: center;
  gap: 10px;
  font-weight: 600;
  font-size: 1.5rem;
  margin-bottom: 1.5rem;
}

.back-btn {
  background: rgb(255, 255, 255);
  border: none;
  border-radius: 50%;
  width: 40px;
  height: 40px;
  font-size: 1.4rem;
  cursor: pointer;
  transition: transform 0.15s ease, background-color 0.25s ease;
}

.back-btn:hover {
  background: rgb(207, 202, 202);
}


.back-btn:active {
  transform: scale(0.9);
}

/* Section */
.settings-section {
  margin-bottom: 1.5rem;
}

.section-title {
  color: #4285f4;
  font-size: 1rem;
  font-weight: 500;
  margin-bottom: 0.5rem;
}

/* Setting Items */
.setting-item {
  font-size: 1.5rem;
  font-size: 500;
  margin-bottom: 0.75rem;
  display: flex;
  align-items: center;
  gap: 10px;
  width: 100%;
  background: none;
  border: none;
  text-align: left;
  padding: 10px 12px;
  border-radius: 10px;
  transition: background-color 0.2s, transform 0.15s;
  cursor: pointer;
}

.setting-item:hover {
  background-color: rgba(0, 0, 0, 0.05);
}


.setting-item img {
  width: 20px;
  height: 20px;
}
</style>
