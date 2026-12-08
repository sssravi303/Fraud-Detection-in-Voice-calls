<template>
  <div class="search-container">
    <img src="@/assets/searchbar.png" alt="Search Bar" class="search-bar-img" />    
  </div>

  <!-- Time and Date Display -->
  <div class="datetime-container">
    <p class="time">{{ currentTime }}</p>
    <p class="date">{{ currentDate }}</p>
  </div>
  
  <div class="icon-grid">
    <img src="@/assets/sbi.webp" alt="SBI" />
    <img src="@/assets/axis.webp" alt="Axis" />
    <img src="@/assets/pnb.webp" alt="PNB" />
    <img src="@/assets/subway.webp" alt="Subway Surfers" />
    <img src="@/assets/whatsapp.webp" alt="WhatsApp" />
    <img src="@/assets/playstore.png" alt="Play Store" />
  </div>
  
  <div class="icon-grid-bottom">
    <button class="menu-btn" @click="goToDialer">
      <img src="@/assets/phone.webp" alt="phone" />
    </button>
    <img src="@/assets/messages.webp" alt="messages" />
    <img src="@/assets/camera.webp" alt="camera" />
  </div>
</template>

<script setup>
import { ref, onMounted, onUnmounted } from "vue";
import { useRouter } from "vue-router";

const router = useRouter();

function goToDialer() {
  router.push("/dialer"); 
}

// 🕒 Time & Date logic
const currentTime = ref("");
const currentDate = ref("");

function updateDateTime() {
  const now = new Date();
  currentTime.value = now.toLocaleTimeString([], { hour: "2-digit", minute: "2-digit" });
  currentDate.value = now.toLocaleDateString([], { weekday: "long", month: "long", day: "numeric" });
}

onMounted(() => {
  updateDateTime();
  const timer = setInterval(updateDateTime, 1000);
  onUnmounted(() => clearInterval(timer));
});
</script>

<style scoped>
.icon-grid {
  display: grid;
  grid-template-columns: repeat(3, 1fr);
  gap: 25px;
  justify-items: center;
  margin-top: 10rem;
}

.icon-grid img {
  width: 64px;
  height: 64px;
  border-radius: 12px;
  box-shadow: 0 2px 6px rgba(0, 0, 0, 0.15);
  transition: transform 0.3s ease;
  cursor: pointer;
}

.icon-grid img:hover {
  transform: scale(1.10);
}

.icon-grid-bottom {
  display: grid;
  grid-template-columns: repeat(3, 1fr);
  gap: 25px;
  justify-items: center;
  margin-top: 6rem;
}

.icon-grid-bottom img {
  width: 64px;
  height: 64px;
  border-radius: 12px;
  box-shadow: 0 2px 6px rgba(0, 0, 0, 0.15);
  transition: transform 0.3s ease;
  cursor: pointer;
}

.icon-grid-bottom img:hover {
  transform: scale(1.10);
}

.search-container {
  display: flex;
  justify-content: center;
  width: 100%;
}

.search-bar-img {
  width: 100%;
}

.menu-btn {
  background: none;
  border: none;
  outline: none;
  padding: 0;
}

.menu-btn:focus,
.menu-btn:active {
  outline: none;
  border: none;
  box-shadow: none;
}

/* 🕓 Added styles for time & date */
.datetime-container {
  text-align: center;
  margin-top: 1rem;
  color: #333;
  font-family: "Roboto", sans-serif;
}

.time {
  font-size: 2rem;
  font-weight: 600;
  margin: 0;
}

.date {
  font-size: 1rem;
  opacity: 0.8;
  margin: 0;
}
</style>
