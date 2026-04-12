<script setup>
import { ref, watch } from "vue";

const props = defineProps({
  open: { type: Boolean, default: false },
  title: { type: String, default: "Please Confirm" },
  message: { type: String, default: "" },
  confirmLabel: { type: String, default: "Confirm" },
  cancelLabel: { type: String, default: "Cancel" },
  acknowledgeText: {
    type: String,
    default: "I understand this action will mark the notice as completed.",
  },
  requireAcknowledge: { type: Boolean, default: true },
  busy: { type: Boolean, default: false },
});

const emit = defineEmits(["confirm", "cancel"]);
const acknowledged = ref(false);

watch(
  () => props.open,
  (isOpen) => {
    if (isOpen) {
      acknowledged.value = false;
    }
  }
);
</script>

<template>
  <div v-if="open" class="modal-backdrop" @click.self="emit('cancel')">
    <div class="modal-card">
      <h3>{{ title }}</h3>
      <p class="modal-message">{{ message }}</p>

      <label v-if="requireAcknowledge" class="inline confirm-check">
        <input v-model="acknowledged" type="checkbox" />
        {{ acknowledgeText }}
      </label>

      <div class="row end">
        <button type="button" class="secondary" :disabled="busy" @click="emit('cancel')">
          {{ cancelLabel }}
        </button>
        <button
          type="button"
          class="danger"
          :disabled="busy || (requireAcknowledge && !acknowledged)"
          @click="emit('confirm')"
        >
          {{ busy ? "Submitting..." : confirmLabel }}
        </button>
      </div>
    </div>
  </div>
</template>
