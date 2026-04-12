<script setup>
import { computed, onMounted, ref } from "vue";
import { useRoute } from "vue-router";
import http from "../api/http";
import { getErrorMessage } from "../utils/getErrorMessage";
import ConfirmModal from "../components/ConfirmModal.vue";

const route = useRoute();

const notice = ref(null);
const loading = ref(false);
const error = ref("");
const responseMessage = ref("");
const acting = ref(false);
const confirmOpen = ref(false);

const canRespond = computed(() => notice.value && notice.value.status === "active");

function formatDateTime(dateStr) {
  return new Date(dateStr).toLocaleString();
}

async function loadNotice() {
  loading.value = true;
  error.value = "";
  try {
    const { data } = await http.get(`/notices/${route.params.id}/`);
    notice.value = data.notice;
  } catch (err) {
    error.value = getErrorMessage(err, "Failed to load notice.");
  } finally {
    loading.value = false;
  }
}

function submitResponse() {
  const message = responseMessage.value.trim();
  if (!message) return;
  confirmOpen.value = true;
}

function cancelResponseConfirm() {
  confirmOpen.value = false;
}

async function confirmResponseSubmit() {
  const message = responseMessage.value.trim();
  if (!message) return;
  acting.value = true;
  try {
    await http.post(`/notices/${route.params.id}/respond/`, { message });
    confirmOpen.value = false;
    responseMessage.value = "";
    await loadNotice();
  } catch (err) {
    error.value = getErrorMessage(err, "Failed to submit response.");
  } finally {
    acting.value = false;
  }
}

async function markComplete() {
  acting.value = true;
  try {
    await http.post(`/notices/${route.params.id}/complete/`);
    await loadNotice();
  } catch (err) {
    error.value = getErrorMessage(err, "Failed to mark as complete.");
  } finally {
    acting.value = false;
  }
}

onMounted(loadNotice);
</script>

<template>
  <section class="panel">
    <h2>Notice Detail</h2>

    <p v-if="loading">Loading detail...</p>
    <p v-if="error" class="error">{{ error }}</p>

    <article v-if="notice" class="stack">
      <div class="row wrap">
        <span class="badge" :class="notice.type">{{ notice.type.toUpperCase() }}</span>
        <span class="badge status" :class="notice.status">{{ notice.status.toUpperCase() }}</span>
      </div>
      <p><strong>Owner:</strong> {{ notice.owner.nickname }} ({{ notice.owner.login_id }})</p>
      <p><strong>Date:</strong> {{ notice.date }}</p>
      <p><strong>Venue:</strong> {{ notice.venue }}</p>
      <p><strong>Contact:</strong> {{ notice.contact }}</p>
      <p><strong>Description:</strong> {{ notice.description }}</p>
      <img v-if="notice.image" :src="notice.image" alt="notice image" class="preview large" />

      <button
        v-if="notice.can_mark_complete && notice.status === 'active'"
        type="button"
        @click="markComplete"
        :disabled="acting"
      >
        {{ acting ? "Processing..." : "Mark Complete" }}
      </button>

      <div class="divider"></div>

      <h3>Responses ({{ notice.responses.length }})</h3>
      <div v-if="notice.responses.length === 0" class="empty">No responses yet.</div>
      <div v-for="response in notice.responses" :key="response.id" class="response-item">
        <p class="meta">
          {{ response.responder.nickname }} ({{ response.responder.login_id }}) at
          {{ formatDateTime(response.created_at) }}
        </p>
        <p>{{ response.message }}</p>
      </div>

      <div v-if="canRespond" class="stack">
        <h3>Respond to this notice</h3>
        <p class="muted soft-warning">Posting a response will complete this notice.</p>
        <textarea v-model="responseMessage" rows="4" placeholder="Write your message here"></textarea>
        <button type="button" @click="submitResponse" :disabled="acting">
          {{ acting ? "Sending..." : "Post Response" }}
        </button>
      </div>

      <p v-else class="muted">This notice is completed and no longer accepts responses.</p>
    </article>

    <ConfirmModal
      :open="confirmOpen"
      :busy="acting"
      title="Confirm Response Submission"
      message="Do you want to post this response? Posting a response will mark this notice as completed."
      confirm-label="Yes, Post Response"
      cancel-label="No, Go Back"
      @cancel="cancelResponseConfirm"
      @confirm="confirmResponseSubmit"
    />
  </section>
</template>
