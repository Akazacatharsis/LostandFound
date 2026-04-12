<script setup>
import { reactive, ref } from "vue";
import { useRouter } from "vue-router";
import http from "../api/http";
import { getErrorMessage } from "../utils/getErrorMessage";

const router = useRouter();
const loading = ref(false);
const error = ref("");

const form = reactive({
  type: "lost",
  date: "",
  venue: "",
  contact: "",
  description: "",
  image: null,
});

function onImageChange(event) {
  const [file] = event.target.files || [];
  form.image = file || null;
}

async function submitNotice() {
  loading.value = true;
  error.value = "";
  try {
    const payload = new FormData();
    payload.append("type", form.type);
    payload.append("date", form.date);
    payload.append("venue", form.venue);
    payload.append("contact", form.contact);
    payload.append("description", form.description);
    if (form.image) {
      payload.append("image", form.image);
    }

    const { data } = await http.post("/notices/", payload, {
      headers: { "Content-Type": "multipart/form-data" },
    });
    router.push(`/notices/${data.notice.id}`);
  } catch (err) {
    error.value = getErrorMessage(err, "Failed to create notice.");
  } finally {
    loading.value = false;
  }
}
</script>

<template>
  <section class="panel narrow">
    <h2>Create Notice</h2>
    <p class="muted">Publish either a lost-item or found-item notice.</p>

    <form @submit.prevent="submitNotice" class="stack">
      <label>
        Type
        <select v-model="form.type">
          <option value="lost">Lost</option>
          <option value="found">Found</option>
        </select>
      </label>
      <label>
        Date
        <input v-model="form.date" type="date" required />
      </label>
      <label>
        Venue
        <input v-model.trim="form.venue" required />
      </label>
      <label>
        Contact
        <input v-model.trim="form.contact" required />
      </label>
      <label>
        Description
        <textarea v-model.trim="form.description" rows="4" required></textarea>
      </label>
      <label>
        Image
        <input type="file" accept="image/*" @change="onImageChange" />
      </label>

      <button type="submit" :disabled="loading">
        {{ loading ? "Publishing..." : "Publish Notice" }}
      </button>
    </form>

    <p v-if="error" class="error">{{ error }}</p>
  </section>
</template>
