import RecentlyViewedPosts from "@/components/recently-viewed-components";
import { StaticPostsSection } from "@/components/static-post-section";
import { Suspense } from "react";

export default async function PostsPage() {
    /* 
    With cacheComponents & partialPrefetching enabled: Uncached fetch() calls outside <Suspense> or "use cache" fail prerendering unless export const instant = false is set.
    With them disabled: Next.js prerenders the route as static (SSG) at build time (○) without requiring <Suspense>, "use cache", or instant = false.   
    */
    return (
        <div className="space-y-8">
            <StaticPostsSection />
            <Suspense fallback={<p>Loading recently viewed post...s</p>}>
                <RecentlyViewedPosts />
            </Suspense>
        </div>
    );
}