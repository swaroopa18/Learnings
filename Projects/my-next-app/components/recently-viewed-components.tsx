import { delay } from '@/lib/delay'
import { cookies } from 'next/headers'

async function RecentlyViewedPosts() {
    await delay(2000)
    const cookiesStore = await cookies()
    return (
        <section className="rounded-lg border border-zinc-200 p-4 space-y-2">
            <div>RecentlyViewedPosts</div>
        </section>
    )
}

export default RecentlyViewedPosts