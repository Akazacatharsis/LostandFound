<script setup>
import { onMounted, reactive, ref } from "vue";
import { RouterLink } from "vue-router";
import http from "../api/http";
import { getErrorMessage } from "../utils/getErrorMessage";
import ConfirmModal from "../components/ConfirmModal.vue";

const notices = ref([]);
const loading = ref(false);
const error = ref("");
const respondingId = ref(null);
const messages = reactive({});
const submitting = ref(false);
const confirmOpen = ref(false);
const pendingNoticeId = ref(null);
const pendingMessage = ref("");

function formatDate(dateStr) {
  return new Date(dateStr).toLocaleDateString();
}

async function loadNotices() {
  loading.value = true;
  error.value = "";
  try {
    const { data } = await http.get("/notices/");
    notices.value = data.notices || [];
  } catch (err) {
    error.value = getErrorMessage(err, "Failed to load notices.");
  } finally {
    loading.value = false;
  }
}

function toggleRespond(id) {
  respondingId.value = respondingId.value === id ? null : id;
}

function submitResponse(noticeId) {
  const message = (messages[noticeId] || "").trim();
  if (!message) return;

  pendingNoticeId.value = noticeId;
  pendingMessage.value = message;
  confirmOpen.value = true;
}

function cancelResponseConfirm() {
  confirmOpen.value = false;
  pendingNoticeId.value = null;
  pendingMessage.value = "";
}

async function confirmResponseSubmit() {
  if (!pendingNoticeId.value || !pendingMessage.value) return;

  submitting.value = true;
  try {
    await http.post(`/notices/${pendingNoticeId.value}/respond/`, { message: pendingMessage.value });
    messages[pendingNoticeId.value] = "";
    respondingId.value = null;
    cancelResponseConfirm();
    await loadNotices();
  } catch (err) {
    error.value = getErrorMessage(err, "Failed to respond.");
  } finally {
    submitting.value = false;
  }
}

onMounted(loadNotices);
</script>

<template>
  <section class="panel">
    <div class="row between">
      <h2>Active Notices</h2>
      <button type="button" @click="loadNotices" :disabled="loading">Refresh</button>
    </div>
    <p class="muted">Each notice supports quick response and detail view.</p>

    <p v-if="loading">Loading notices...</p>
    <p v-if="error" class="error">{{ error }}</p>

    <div v-if="!loading && notices.length === 0" class="empty">No active notices at the moment.</div>

    <div class="card-grid">
      <article v-for="notice in notices" :key="notice.id" class="card">
        <div class="badge" :class="notice.type">{{ notice.type.toUpperCase() }}</div>
        <h3>{{ notice.venue }}</h3>
        <p><strong>Date:</strong> {{ formatDate(notice.date) }}</p>
        <p><strong>Contact:</strong> {{ notice.contact }}</p>
        <p class="clamp">{{ notice.description }}</p>
        <img v-if="notice.image" :src="notice.image" alt="notice image" class="preview" />

        <div class="row">
          <button type="button" @click="toggleRespond(notice.id)">Respond</button>
          <RouterLink :to="`/notices/${notice.id}`" class="button-link">View</RouterLink>
        </div>

        <div v-if="respondingId === notice.id" class="stack">
          <p class="muted soft-warning">Posting a response will complete this notice.</p>
          <textarea v-model="messages[notice.id]" rows="3" placeholder="Write your response message"></textarea>
          <button type="button" @click="submitResponse(notice.id)" :disabled="submitting">
            {{ submitting ? "Submitting..." : "Send Response" }}
          </button>
        </div>
      </article>
    </div>

    <ConfirmModal
      :open="confirmOpen"
      :busy="submitting"
      title="Confirm Response Submission"
      message="Do you want to post this response? Posting a response will mark this notice as completed."
      confirm-label="Yes, Post Response"
      cancel-label="No, Go Back"
      @cancel="cancelResponseConfirm"
      @confirm="confirmResponseSubmit"
    />
  </section>
</template>
