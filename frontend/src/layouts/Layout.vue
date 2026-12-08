<template>
<body>
	<div class="layout-container">
		<div class="main">
			<div class="side left">
				<div class="dash left top"></div>
				<div class="audio">
					<div class="side ringer"></div>
					<div class="side volume up"></div>
					<div class="side volume down"></div>
				</div>
				<div class="dash left bottom"></div>
			</div> 
			<div class="iphone" id="iphone">
				<div class="dash top"></div>
				<div class="inner" id="inner">
					<div class="top">
						<div class="left">
                            <span class="time">{{ currentTime }}</span>
						</div>
						<div class="center" id="center">	
							<div class="mic" id="mic">
							</div>
							<div class="cam">
							</div>
						</div>
						<div class="right">
							<div class="container">
								<img src="/icons/wifi.png" class="wifi">
                                <img src="/icons/signal.png" class="signal">
								<img src="/icons/battery.png" class="battery">
							</div>
						</div>

					</div>
                    <main class="phone-screen">
                        <router-view />
                    </main>
                    <div class="home-indicator" @click="goToHome"></div>
				</div>
			</div>
			<div class="side right">
				<div class="dash right top"></div>
				<div class="side power" onclick="turnOff()"></div>
				<div class="dash right bottom"></div>
			</div>
			
		</div>
		<transition name="fade">
		<div v-if="['/scamshield', '/incomingcall', '/','/dialer'].includes($route.path)" class="below-phone-buttons">
			<button class="below-phone-btn" @click="receivecall(0)">Receive Call 1</button>
			<button class="below-phone-btn" @click="receivecall(1)">Receive Call 2</button>
			<button class="below-phone-btn" @click="receivecall(2)">Receive Call 3</button>
		</div>
		</transition>
	</div>
</body>
</template>

<script setup>
import { ref, onMounted, onUnmounted } from 'vue'
import { useRouter } from 'vue-router'

const router = useRouter()
const currentTime = ref(getTime())



// Function to get current time in hh:mm format
function getTime() {
  const now = new Date();
  let hours = now.getHours();
  const minutes = now.getMinutes();
  const ampm = hours >= 12 ? "PM" : "AM";
  hours = hours % 12 || 12; // convert 0 -> 12 for midnight
  return `${hours.toString().padStart(2, "0")}:${minutes
    .toString()
    .padStart(2, "0")} ${ampm}`;
}

let timer
onMounted(() => {
  timer = setInterval(() => {
    currentTime.value = getTime()
  }, 1000)
})
onUnmounted(() => {
  clearInterval(timer)
})

function goToHome() {
  router.push('/')
}
function receivecall(index) {
  router.push({
    path: "/incomingcall",
    query: { index: index.toString() } 
  });
}
</script>

<style scoped>
body, html {
	height: 100%;
    margin: -1%;
    padding: 0;
	display: flex;
	justify-content: center;
	/* flex-direction: column; */
	align-items: center;
	font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, Oxygen, Ubuntu, Cantarell, 'Open Sans', 'Helvetica Neue', sans-serif;
	font-size: 16px;
	background-color: #1f2025;
	color: #000000;
}


.main {
	box-shadow: 20px 18px 13px 3px rgba(34, 34, 34, 0.4);
	border-radius: 40px;
	display: flex;
	transform: scale(0.9);
}

.iphone {
	border-radius: 40px;
	width: 390px;
	height: 844px;
	box-shadow: 0 0 0px 4.34px #2a2828;
	border: 10px solid #000000;
	background-color: #ffffff;
    background-position: center;
    background-repeat: no-repeat; 
    background-size: cover; 
	z-index: 2;
}

.side > *:not(.dash) {
	cursor: pointer;
}

.side.power {
	height: 90px;
	width: 6px;
	border-top-right-radius: 8px;
	border-bottom-right-radius: 8px;
	background-color: #515052;
	margin-top: 120px;
	position: relative;
	left: 4px;
	z-index: 1;
}

.side.power:active {
	left: 2px;
}

.audio {
	margin-top: 70px;
}

.audio .side.ringer {
	height: 30px;
	width: 6px;
	border-top-left-radius: 8px;
	border-bottom-left-radius: 8px;
	background-color: #515052;
	/* margin-top: 160px; */
	position: relative;
	right: 4px;
}

.autio .side.volume {
	cursor: pointer;
}

.audio .side.volume:active {
	right: 2px !important;
}

.audio .side.volume.up {
	height: 50px;
	width: 6px;
	border-top-left-radius: 8px;
	border-bottom-left-radius: 8px;
	background-color: #515052;
	margin-top: 20px;
	position: relative;
	right: 4px;
}

.audio .side.volume.down {
	height: 50px;
	width: 6px;
	border-top-left-radius: 8px;
	border-bottom-left-radius: 8px;
	background-color: #515052;
	margin-top: 20px;
	position: relative;
	right: 4px;
}

.dash {
	width: 5px;
	height: 4px;
	background: #67666b;
	position: relative;
}

.dash.left, .dash.right {
	margin-top: 70px;
	left: 2px;
	z-index: 3;
	width: 4px;
}

.dash.right {
	left: 0.5px;
}

.dash.left.bottom {
	margin-top: 450px;
}


.dash.right.bottom {
	margin-top: 470px;
}

.iphone .dash.top {
	bottom: 14px;
	left: 300px;
}

.iphone .dash.bottom {
	top: 15px;
	left: 60px;
}
	

.iphone .inner {
	width: 100%;
	height: 100%;
	border-radius: 40px;
	display: flex;
	flex-direction: column;
	position: relative;
	bottom: 5px;
	transition-duration: 0.4s;
}

.iphone .inner .top {
	display: flex;
	justify-content: center;
	padding-left: 20px;
	padding-right: 20px;
}

.iphone .inner .top > * {
	/* border: 2px solid red; */
	height: 30px;
}

.iphone .inner .left, .iphone .inner .right {
	padding-top: 8px;
	width: 83px;
	text-align: center;
}

.iphone .inner .top .center {
	
	width: 209px;
	border-bottom-left-radius: 20px;
	border-bottom-right-radius: 20px;
	background-color: #000000;
	display: flex;
}

.iphone .inner .top .center .mic {
	box-shadow: inset 0px -3px 3px 0px rgba(255, 255, 255, 0.2);
	height: 8px;
	width: 50px;
	/* margin-left: auto; */
	/* margin-right: auto; */
	position: relative;
	left: 60px;
	top: 5px;
	border-radius: 20px;
}

.iphone .inner .top .center .cam {
	border-radius: 50%;
	/* background-color: #2d4d76; */
	width: 10px;
	height: 10px;
	box-shadow: inset 0px -3px 2px 0px rgb(45, 77, 118);
	position: relative;
	top: 5px;
	left: 80px;
}

.iphone .inner .top .right {
	display: flex;
	gap: 5px;
}

.iphone .inner .top .right .container {
	display: flex;
	gap: 5px;
}

.iphone .inner .top .right .line {
	height: 3px;
	width: 50px;
	background-color: #737185;
	border-radius: 4px;
	position: relative;
	top: 5px;
	margin-left: auto;
	margin-right: auto;
}

.iphone .inner .top .right .signal {
	/* color: #ffffff; */
	margin-left: 3px;
	font-size: 20px;
    top:3px;
}

.iphone .inner .top .right .battery, .iphone .inner .top .right .wifi {
	position: relative;
	top: 3px;
}


.iphone .inner .top .right .wifi {
	color: #000000;
	width: 18px;
	height: 13px;
}
.iphone .inner .top .right .signal {
	color: #000000;
	width: 22px;
	height: 15px;
}
.iphone .inner .top .right .battery {
	width: 25px;
	height: 13px;
}

.iphone .inner .swipe {
	margin: auto;
	margin-top: 440px;
	animation: upDisappear 4s infinite;
	opacity: 0;
	position: relative;
}


.iphone .inner .home {
	border-radius: 20px;
	width: 170px;
	height: 6.64px;
	margin: auto;
	margin-bottom: 10.62px;
	background-color: #fffcff; 
	z-index: 2;
	animation: up 4s infinite;
	position: relative;
	cursor: pointer;	
}
.iphone .inner .home.cam {
	animation: none;
}

.iphone .inner .content {
	display: flex;
	flex-direction: column;
	align-items: center;
}

.iphone .inner .content .lock {
	margin-top: 30px;
}

.iphone .inner .content .time { 
	font-size: 80px;
	margin-top: 10px;
}

.iphone .inner .content .date {
	font-size: 20px;
}

.iphone .inner .buttons {
	display: flex;
	justify-content: center;
	align-items: center;

	gap: 200px;
	
	position: relative;
	
	top: 60%;
}

.iphone .inner .buttons button {
	cursor: pointer;
	border-radius: 50%;
	background-color: #1d2145;
	border: none;
	padding: 10px;
	width: 50px;
	height: 50px;
	margin-bottom: 50px;
	transition-duration: 0.1s;
}

.iphone .inner .buttons button:active {
	transform: scale(1.5);
	background-color: #121424;
}


.iphone .inner .buttons button.torch img {
	
	height: 30px;	
}

.iphone .inner .buttons button.camera img {
	width: 30px;
}




@media only screen and (max-width: 500px) {

	html, body {
		overflow: hidden;
	}

	.main {
		transform: scale(0.7);
	}

	.iphone .inner .content .top {
		height: 70px !important;
	}

	.iphone .inner .content .bottom {
		top: 261% !important;
		height: 150px !important;
	}

	.iphone .inner .content .bottom .main {
    position: relative !important;
    left: -100px !important;
    width: 150% !important;
    bottom: 20px !important;
		gap: 140px !important;
	}

	.iphone .inner .content .bottom .main .photos {
		width: 60px !important;
		height: 60px !important;
	}

	.iphone .inner .content .bottom .main .border {
		width: 80px !important;
		height: 80px !important;
	}

	.iphone .inner .content .bottom .main .border .capture {
		width: 70px !important;
		height: 70px !important;
	}

	.iphone .inner .content .bottom .main .rotate {
		width: 40px !important;
		height: 35px !important;
	}

	.live-time {
        font-family: "SF Pro Text", "Helvetica Neue", "Arial", sans-serif;
        font-weight: 500;
        font-size: 13px;
		color: #000000;
    }
}

.home-indicator {
    position: absolute;
    bottom: 8px;
    left: 50%;
    transform: translateX(-50%);
    width: 140px;
    height: 5px;
    background-color: #000;
    border-radius: 5px;
    cursor: pointer;
    transition: background-color 0.2s;
}

.home-indicator:active {
    background-color: #444;
}

.below-phone-buttons {
  position: absolute;      
  right: -220px;             
  top: 50%;                 
  transform: translateY(-50%);
  display: flex;
  flex-direction: column;
  align-items: center;
  gap: 15px;
  z-index: 10;
}

.below-phone-btn {
  background-color: #383c3f;
  color: white;
  border: none;
  border-radius: 25px;
  padding: 12px 26px;
  font-size: 16px;
  font-weight: 500;
  cursor: pointer;
  transition: all 0.2s ease-in-out;
  box-shadow: 0 4px 10px rgba(0, 0, 0, 0.2);
}

.below-phone-btn:hover {
  background-color: #1d60ae;
  transform: scale(1.05);
}

.below-phone-btn:active {
  transform: scale(0.95);
}

.fade-enter-active, .fade-leave-active {
  transition: opacity 0.5s;
}
.fade-enter-from, .fade-leave-to {
  opacity: 0;
}
.layout-container {
  position: relative; 
  display: flex;
  justify-content: center;
  align-items: center;
  height: 100vh;
}
</style>