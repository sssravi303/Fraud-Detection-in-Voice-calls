<template>
  <div class="phone">
    <!-- Header -->
    <div class="header">
      <button class="back-btn" @click="goBack">←</button>
      <h2>Official Bank info</h2>
    </div>

    <!-- Content -->
    <div class="content">
      <button class="info-btn" v-for="(item, index) in infoList" :key="index">
        {{ item }}
      </button>
    </div>
  </div>
</template>

<script setup>
import { useRouter } from "vue-router";
const router = useRouter();

const infoList = [
  "Banking Sites",
  "Banking customer care info",
  "Banking apps",
];

function goBack() {
  router.push("/scamshield"); // go back to Scam Shield page
}
</script>

<style scoped>
/* Phone mockup */
.phone {
  background: white;
  display: flex;
  flex-direction: column;
  overflow: hidden;
}

/* Header */
.header {
  display: flex;
  align-items: center;
  padding: 15px 20px;
  font-size: 1.4rem;
  font-weight: 600;
  gap: 10px;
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

/* Content */
.content {
  flex-grow: 1;
  display: flex;
  flex-direction: column;
  align-items: center;
  gap: 18px;
  padding: 40px 20px;
}

/* Buttons */
.info-btn {
  width: 90%;
  padding: 12px;
  font-size: 1rem;
  background: white;
  border: 2px solid gray;
  border-radius: 8px;
  cursor: pointer;
  transition: all 0.3s ease;
  font-weight: 500;
}
.info-btn:hover {
  background: #007aff;
  color: white;
  transform: scale(1.05);
  border-color: #007aff;
}
.info-btn:active {
  transform: scale(0.98);
}
</style>
