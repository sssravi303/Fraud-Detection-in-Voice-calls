<template>
  <div class="incoming-call">
    <h3>Incoming Call...</h3>
    <h2>{{ caller.name }}</h2>
    <p class="phone-number">{{ caller.number }}</p>

    <div class="call-buttons">
      <button class="accept-btn" @click="opencallscreen"></button>
      <button class="reject-btn" @click="rejectcall"></button>
    </div>
  </div>
</template>

<script setup>
import { computed } from "vue";
import { useRoute, useRouter } from "vue-router";

const route = useRoute();
const router = useRouter();

const callers = [
  { name: "Unknown Caller 1", number: "+91 9876543210" },
  { name: "Unknown Caller 2", number: "+91 9123456780" },
  { name: "Unknown Caller 3", number: "+91 9988776655" },
];

// Parse query correctly
const index = computed(() => parseInt(route.query.index || "0"));
const caller = computed(() => callers[index.value]);

// -- Function to send audio to backend ---
function sendAudioToBackend(idx) {
  console.log(`Signaling backend to process recording #${idx}...`);
  fetch("http://localhost:5000/trigger_processing", {
    method: "POST",
    headers: {
      "Content-Type": "application/json", // We are sending JSON text, not a file
    },
    // We just send the ID, e.g., { "audio_id": 0 }
    body: JSON.stringify({ audio_id: idx }),
  })
  .then(res => res.json())
  .then(data => console.log(" Backend confirmed:", data))
  .catch(err => console.error(" Backend error:", err));
}

function opencallscreen() {
  // 1. Trigger the backend processing
  if (caller.value) {
    sendAudioToBackend(index.value);

    // 2. Navigate to the active call screen
    router.push({
      path: "/callscreen",
      query: { 
        name: caller.value.name, 
        number: caller.value.number,
        index: index.value 
      },
    });
  } else {
    console.error("Cannot accept call: Invalid caller index");
  }
}

function rejectcall() {
  router.push("/");
}
</script>

<style scoped>
.incoming-call {
  text-align: center;
  margin-top: 80px;
  color: #000;
  position: relative;
}

.incoming-call h3 {
  font-size: 18px;
  color: #666;
  margin-bottom: 10px;
}

.incoming-call h2 {
  font-size: 28px;
  font-weight: 600;
  margin-bottom: 10px;
}

.phone-number {
  font-size: 20px;
  color: #333;
  margin-bottom: 60px;
}

/* Call buttons */
.call-buttons {
  display: flex;
  justify-content: space-around;
  margin-top: 480px;
}

.accept-btn,
.reject-btn {
  width: 70px;
  height: 70px;
  border-radius: 50%;
  border: none;
  background-size: 178%;
  background-repeat: no-repeat;
  background-position: center;
  cursor: pointer;
  transition: all 0.2s ease;
}

/* Accept button */
.accept-btn {
  background-image: url('@/assets/accept.png');
}

/* Reject button */
.reject-btn {
  background-image: url('@/assets/reject.png');
  background-size: 120%;
}

.accept-btn:hover,
.reject-btn:hover {
  opacity: 0.8;
  transform: scale(1.05);
}
</style>
