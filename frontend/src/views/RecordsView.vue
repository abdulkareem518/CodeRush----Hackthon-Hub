<script setup>
import { onMounted, ref } from 'vue'
import { useRouter } from 'vue-router'
import { getMe, listForms } from '../api/client'

const router = useRouter()
const records = ref([])
const error = ref('')
const loading = ref(true)

onMounted(async () => {
  try {
    await getMe()
    records.value = await listForms()
  } catch (err) {
    if (err.status === 401) {
      router.push('/login')
      return
    }
    error.value = err.message
  } finally {
    loading.value = false
  }
})
</script>

<template>
  <section class="panel">
    <h1>Stored records</h1>
    <p v-if="loading">Loading…</p>
    <p v-else-if="error" class="err">{{ error }}</p>
    <p v-else-if="records.length === 0">No records yet.</p>
    <ul v-else class="records">
      <li v-for="record in records" :key="record.id">
        <strong>{{ record.name }}</strong>
        <span>{{ record.email }}</span>
        <span>{{ record.sensitive_data }}</span>
        <small>{{ new Date(record.created_at).toLocaleString() }}</small>
      </li>
    </ul>
  </section>
</template>
