import { getPosts } from "@/lib/utils";
import Link from "next/link";

type Post = {
    id: number;
    title: string;
};


export async function StaticPostsSection() {
    const posts: Post[] = await getPosts();

    return (
        <section className="space-y-4">
            <h1 className="text-center text-4xl font-semibold text-zinc-950 sm:text-5xl">
                Posts
            </h1>

            <ul className="space-y-3">
                {posts.slice(0, 5).map((post) => (
                    <li key={post.id}>
                        <Link
                            href={`/posts/${post.id}`}
                            className="text-lg font-semibold text-zinc-950 hover:text-zinc-600"
                        >
                            {post.title.charAt(0).toUpperCase() + post.title.slice(1)}
                        </Link>
                    </li>
                ))}
            </ul>
        </section>
    );
}
