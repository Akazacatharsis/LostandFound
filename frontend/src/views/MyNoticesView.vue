<script setup>
import { onMounted, ref } from "vue";
import { RouterLink } from "vue-router";
import http from "../api/http";
import { getErrorMessage } from "../utils/getErrorMessage";

const loading = ref(false);
const error = ref("");
const created = ref([]);
const responded = ref([]);
const acting = ref(false);

async function loadMyNotices() {
  loading.value = true;
  error.value = "";
  try {
    const { data } = await http.get("/my-notices/");
    created.value = data.created || [];
    responded.value = data.responded || [];
  } catch (err) {
    error.value = getErrorMessage(err, "Failed to load my notices.");
  } finally {
    loading.value = false;
  }
}

async function markComplete(noticeId) {
  acting.value = true;
  try {
    await http.post(`/notices/${noticeId}/complete/`);
    await loadMyNotices();
  } catch (err) {
    error.value = getErrorMessage(err, "Failed to mark notice complete.");
  } finally {
    acting.value = false;
  }
}

onMounted(loadMyNotices);
</script>

<template>
  <section class="panel">
    <h2>My Notices</h2>
    <p class="muted">Includes notices you created and notices you responded to.</p>

    <p v-if="loading">Loading...</p>
    <p v-if="error" class="error">{{ error }}</p>

    <div class="split">
      <div class="panel-sub">
        <h3>Created By Me</h3>
        <div v-if="created.length === 0" class="empty">No created notices yet.</div>
        <div v-for="notice in created" :key="notice.id" class="list-item">
          <p><strong>{{ notice.type.toUpperCase() }}</strong> - {{ notice.venue }}</p>
          <p class="meta">Status: {{ notice.status }}</p>
          <div class="row">
            <RouterLink :to="`/notices/${notice.id}`" class="button-link">View</RouterLink>
            <button
              v-if="notice.status === 'active'"
              type="button"
              @click="markComplete(notice.id)"
              :disabled="acting"
            >
              Mark Complete
            </button>
          </div>
        </div>
      </div>

      <div class="panel-sub">
        <h3>Responded By Me</h3>
        <div v-if="responded.length === 0" class="empty">No responses yet.</div>
        <div v-for="notice in responded" :key="notice.id" class="list-item">
          <p><strong>{{ notice.type.toUpperCase() }}</strong> - {{ notice.venue }}</p>
          <p class="meta">Status: {{ notice.status }}</p>
          <RouterLink :to="`/notices/${notice.id}`" class="button-link">View</RouterLink>
        </div>
      </div>
    </div>
  </section>
</template>
