import { createRouter, createWebHistory } from 'vue-router'

import RegisterView from '../views/RegisterView.vue'
import LoginView from '../views/LoginView.vue'
import ChangePasswordView from '../views/ChangePasswordView.vue'
import FormView from '../views/FormView.vue'
import RecordsView from '../views/RecordsView.vue'

const routes = [
  { path: '/', redirect: '/login' },
  { path: '/register', name: 'register', component: RegisterView },
  { path: '/login', name: 'login', component: LoginView },
  { path: '/change-password', name: 'change-password', component: ChangePasswordView },
  { path: '/form', name: 'form', component: FormView },
  { path: '/records', name: 'records', component: RecordsView },
]

const router = createRouter({
  history: createWebHistory(),
  routes,
})

export default router
