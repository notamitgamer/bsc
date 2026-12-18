import { onMounted, onBeforeUnmount } from 'vue'
import { useRouter } from 'vitepress'

// Remembers which sidebar groups the reader opened, so they stay open between pages and visits.
const KEY = 'bsc_sidebar_open'

function load(): Set<string> {
  try { return new Set(JSON.parse(localStorage.getItem(KEY) || '[]')) } catch { return new Set() }
}
function save(s: Set<string>) {
  try { localStorage.setItem(KEY, JSON.stringify([...s])) } catch { /* storage unavailable */ }
}
function keyOf(item: Element): string {
  const parts: string[] = []
  for (let e: Element | null = item; e; e = e.parentElement?.closest('.VPSidebarItem') ?? null) {
    parts.unshift(e.querySelector(':scope > .item .text')?.textContent?.trim() ?? '')
  }
  return parts.join(' / ')
}

export function useSidebarMemory() {
  const router = useRouter()
  let timer: number | undefined

  const restore = () => {
    clearTimeout(timer)
    timer = window.setTimeout(() => {
      const open = load()
      if (!open.size) return
      document.querySelectorAll<HTMLElement>('.VPSidebarItem.collapsed').forEach((item) => {
        if (open.has(keyOf(item))) item.querySelector<HTMLElement>(':scope > .item > .caret')?.click()
      })
    }, 120)
  }

  const onClick = (e: MouseEvent) => {
    const row = (e.target as Element | null)?.closest('.VPSidebarItem > .item')
    const item = row?.parentElement
    if (!row || !item || !row.querySelector(':scope > .caret')) return
    setTimeout(() => {
      const open = load()
      const k = keyOf(item)
      item.classList.contains('collapsed') ? open.delete(k) : open.add(k)
      save(open)
    }, 0)
  }

  onMounted(() => {
    // capture phase: VitePress stops the caret's click from bubbling
    document.addEventListener('click', onClick, true)
    restore()
    const prev = router.onAfterRouteChange
    router.onAfterRouteChange = async (to) => { await prev?.(to); restore() }
  })
  onBeforeUnmount(() => document.removeEventListener('click', onClick, true))
}
