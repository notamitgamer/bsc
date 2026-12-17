<script setup>
import { ref, onMounted } from 'vue'

const isVisible = ref(false)
const isFirstVisit = ref(true)

const STORAGE_KEY = 'terms_acknowledged_deploy_id'
const currentDeployId = import.meta.env.VITE_DEPLOY_ID || 'deploy_v1'

onMounted(() => {
  const lastAcknowledgedId = localStorage.getItem(STORAGE_KEY)

  if (!lastAcknowledgedId) {
    isFirstVisit.value = true
    isVisible.value = true
  } else if (lastAcknowledgedId !== currentDeployId) {
    isFirstVisit.value = false
    isVisible.value = true
  }
})

const acceptTerms = () => {
  localStorage.setItem(STORAGE_KEY, currentDeployId)
  isVisible.value = false
}
</script>

<template>
  <Transition name="slide-up">
    <div v-if="isVisible" class="terms-banner-wrapper" role="alert">
      <div class="terms-banner">
        <p class="banner-text">
          <template v-if="isFirstVisit">
            This is an open-source, <a href="https://github.com/notamitgamer/bsc/blob/main/LICENSE" class="banner-link"><strong>MIT-licensed</strong></a>
            code index — please use it as a study reference, not a copy-paste source.
            By browsing, you agree to <a href="/terms" class="banner-link">Terms</a>.
          </template>
          <template v-else>
            Site has been updated — checkout the <a href="/changelog" class="banner-link">Changelog</a>.
          </template>
        </p>
        <div class="banner-actions">
          <button class="banner-btn" @click="acceptTerms" aria-label="Dismiss">OK</button>
        </div>
      </div>
    </div>
  </Transition>
</template>

<style scoped>
.terms-banner-wrapper {
  position: fixed;
  bottom: 0;
  left: 0;
  width: 100vw;
  z-index: 99999;
  pointer-events: none;
}

.terms-banner {
  pointer-events: auto;
  width: 100%;
  background: var(--nb-bg2, var(--vp-c-bg-alt));
  color: var(--vp-c-text-1);
  border-top: 1px solid var(--vp-c-divider);
  padding: 12px 16px calc(12px + env(safe-area-inset-bottom)) 16px;
  font-family: var(--vp-font-family-base);
  display: flex;
  align-items: center;
  gap: 16px;
  max-width: var(--vp-layout-max-width, 100%);
  margin: 0 auto;
}

.banner-text {
  margin: 0;
  font-size: 14px;
  font-weight: 400;
  line-height: 1.5;
  color: var(--vp-c-text-1);
  flex: 1;
}

.banner-link {
  color: var(--vp-c-text-1);
  text-decoration: underline;
  text-underline-offset: 3px;
  font-weight: 500;
  cursor: pointer;
}

.banner-link:hover {
  color: var(--vp-c-brand-1);
}

.banner-actions {
  flex-shrink: 0;
}

.banner-btn {
  background-color: var(--nb-btn, #fff);
  color: var(--nb-btn-tx, #000);
  padding: 8px 20px;
  border-radius: 0;
  font-size: 14px;
  font-weight: 500;
  border: 1px solid var(--nb-btn, #fff);
  cursor: pointer;
  white-space: nowrap;
}

@media (max-width: 640px) {
  .terms-banner {
    align-items: flex-start;
    flex-direction: column;
    gap: 10px;
  }
}

.slide-up-enter-active,
.slide-up-leave-active {
  transition: transform 0.3s cubic-bezier(0.16, 1, 0.3, 1), opacity 0.3s ease;
}

.slide-up-enter-from,
.slide-up-leave-to {
  transform: translateY(100%);
  opacity: 0;
}
</style>