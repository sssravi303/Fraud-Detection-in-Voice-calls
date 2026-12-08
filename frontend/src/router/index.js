import { createRouter, createWebHistory } from 'vue-router'



import Home from '../views/home.vue'
import Dialer from '../views/Dialer.vue'
import Settings from '../views/settings.vue'
import Scamshield from '../views/scamshield.vue'
import Incomingcall from '../views/Incomingcall.vue'
import Callscreen from '../views/Callscreen.vue'
import Bankdetails from '../views/bankdetails.vue'

const routes = [
  { path: '/', name: 'home', component: Home },
  { path: '/dialer', name: 'dialer', component: Dialer },
  { path: '/settings', name: 'settings', component: Settings },
  { path: '/scamshield', name: 'scamshield', component: Scamshield },
  {
  path: "/incomingcall",
  name: "incomingcall",
  component: Incomingcall
},
{
  path: "/callscreen",
  name: "callscreen",
  component: Callscreen
},
  { path: '/bankdetails', name: 'bankdetails', component: Bankdetails },
]

const router = createRouter({
  history: createWebHistory(),
  routes
})

export default router