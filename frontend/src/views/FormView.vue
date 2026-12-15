<script setup>
import { onMounted, ref } from 'vue'
import { useRouter } from 'vue-router'
import { getMe, submitForm } from '../api/client'

const router = useRouter()
const name = ref('')
const email = ref('')
const sensitiveData = ref('')
const message = ref('')
const error = ref('')
const loading = ref(false)

onMounted(async () => {
  try {
    await getMe()
  } catch {
    router.push('/login')
  }
})

async function onSubmit() {
  error.value = ''
  message.value = ''
  loading.value = true
  try {
    await submitForm({
      name: name.value,
      email: email.value,
      sensitive_data: sensitiveData.value,
    })
    message.value = 'Saved. Opening records…'
    name.value = ''
    email.value = ''
    sensitiveData.value = ''
    router.push('/records')
  } catch (err) {
    error.value = err.message
  } finally {
    loading.value = false
  }
}
</script>

<template>
  <section class="panel">
    <h1>Submit form</h1>
    <form class="stack" @submit.prevent="onSubmit">
      <label>
        Full name
        <input v-model="name" type="text" required minlength="2" />
      </label>
      <label>
        Email
        <input v-model="email" type="email" required />
      </label>
      <label>
        Sensitive data
        <input v-model="sensitiveData" type="text" required />
      </label>
      <button type="submit" :disabled="loading">
        {{ loading ? 'Submitting…' : 'Submit' }}
      </button>
    </form>
    <p v-if="message" class="ok">{{ message }}</p>
    <p v-if="error" class="err">{{ error }}</p>
  </section>
</template>
