<script setup>
import { ref } from 'vue'
import { useRouter } from 'vue-router'
import { register } from '../api/client'

const router = useRouter()
const username = ref('')
const email = ref('')
const password = ref('')
const message = ref('')
const error = ref('')
const loading = ref(false)

async function onSubmit() {
  error.value = ''
  message.value = ''
  loading.value = true
  try {
    await register({
      username: username.value,
      email: email.value,
      password: password.value,
    })
    message.value = 'Account created. You can log in now.'
    setTimeout(() => router.push('/login'), 800)
  } catch (err) {
    error.value = err.message
  } finally {
    loading.value = false
  }
}
</script>

<template>
  <section class="panel">
    <h1>Register</h1>
    <form class="stack" @submit.prevent="onSubmit">
      <label>
        Username
        <input v-model="username" type="text" required minlength="3" />
      </label>
      <label>
        Email
        <input v-model="email" type="email" required />
      </label>
      <label>
        Password
        <input v-model="password" type="password" required minlength="8" />
      </label>
      <button type="submit" :disabled="loading">
        {{ loading ? 'Creating…' : 'Create account' }}
      </button>
    </form>
    <p v-if="message" class="ok">{{ message }}</p>
    <p v-if="error" class="err">{{ error }}</p>
  </section>
</template>
