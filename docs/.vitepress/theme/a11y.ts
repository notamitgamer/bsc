import { onMounted } from 'vue'
import { useRouter } from 'vitepress'

// VitePress's in-page prev/next footer is a <footer>, which makes a second "contentinfo" landmark
// next to the site footer. Mark it as a labelled group instead.
export function useA11yPatches() {
  const router = useRouter()
  const patch = () => {
    const f = document.querySelector('.VPDocFooter')
    if (f) { f.setAttribute('role', 'group'); f.setAttribute('aria-label', 'Previous and next page') }
  }
  onMounted(() => {
    patch()
    const prev = router.onAfterRouteChange
    router.onAfterRouteChange = async (to) => { await prev?.(to); setTimeout(patch, 50) }
  })
}
