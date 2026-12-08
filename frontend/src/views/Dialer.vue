<template>
  <div class="dialer-container">
    <!-- Header -->
    <div class="header">
      <h1>Recents</h1>
      <button class="menu-btn" @click="goToSettings">
        <img src="@/assets/dots.png" alt="Menu" />
      </button>
    </div>

    <!-- Recents List -->
    <div class="recents">
      <div class="recent-item">
        <img src="@/assets/avatar.png" alt="Avatar" />
        <h2>+91 1234567890</h2>
        <img src="@/assets/mobile.png" alt="Call" />
      </div>
      <div class="recent-item">
        <img src="@/assets/avatar.png" alt="Avatar" />
        <h2>+91 9876543210</h2>
        <img src="@/assets/mobile.png" alt="Call" />
      </div>
    </div>

    <!-- Keypad -->
    <div class="keypad">
      <div class="row">
        <button>1</button>
        <button>2</button>
        <button>3</button>
      </div>
      <div class="row">
        <button>4</button>
        <button>5</button>
        <button>6</button>
      </div>
      <div class="row">
        <button>7</button>
        <button>8</button>
        <button>9</button>
      </div>
      <div class="row">
        <button>*</button>
        <button>0</button>
        <button>#</button>
      </div>

      <div class="call-btn">
        <button>
          <img src="@/assets/mobile.png" alt="Call" />
        </button>
      </div>
    </div>
  </div>
</template>

<script setup>
import { useRouter } from "vue-router";

const router = useRouter();

function goToSettings() {
  router.push("/settings"); 
}
</script>

<style scoped>
.dialer-container {
  display: flex;
  flex-direction: column;
  color: black;
  background-color: #fff;
  /* position: relative; */
}

/* Header */
.header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  padding: 15px 20px;
  border-bottom: 1px solid #928a8a;
}

.header h1 {
  font-size: 28px;
  font-weight: 500;
  margin: 0;
}

.header img {
  width: 24px;
  height: 24px;
}

.menu-btn {
  background: none;
  border: none;
  cursor: pointer;
  padding: 8px;
  border-radius: 50%;
}

.menu-btn:hover {
  background-color: rgba(0, 0, 0, 0.1);
}

/* Recents */
.recents {
  flex: 1;
  overflow-y: auto;
  padding: 10px 20px;
}

.recent-item {
  display: flex;
  align-items: center;
  justify-content: space-between;
  border: 1.5px solid #806d6d;
  border-radius: 10px;
  padding: 12px 18px;
  margin-bottom: 10px;
}

.recent-item img {
  width: 28px;
  height: 28px;
}

.recent-item h2 {
  font-size: 20px;
  font-weight: 500;
  margin: 0;
}

/* Keypad */
.keypad {
  position: absolute;
  bottom: 0;
  width: 79%;
  height: 51%;
  background: rgb(227, 230, 232);
  padding: 20px 40px;
  box-shadow: 0 -2px 10px rgba(12, 12, 12, 0.2);
  border-bottom-left-radius: 30px;
  border-bottom-right-radius: 30px;
}


.row {
  display: flex;
  justify-content: space-between;
  margin-bottom: 18px;
}

.row button {
  width: 70px;
  height: 70px;
  font-size: 26px;
  font-weight: 500;
  border: none;
  border-radius: 50%;
  background-color: transparent;
  transition: background-color 0.2s ease;
  cursor: pointer;
}

.row button:hover {
  background-color: rgba(0, 0, 0, 0.1);
}

/* Call Button */
.call-btn {
  display: flex;
  justify-content: center;
  margin-top: 10px;
}

.call-btn button {
  background-color: #28c76f;
  border: none;
  border-radius: 50%;
  padding: 12px;
  cursor: pointer;
  transition: background-color 0.2s ease;
}

.call-btn button:hover {
  background-color: #38a066;
}

.call-btn img {
  width: 45px;
  height: 45px;
}
</style>
