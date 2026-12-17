import { createHashHistory, createRouter, Link } from "@tanstack/react-router";
import { routeTree } from "./routeTree.gen";

export const router = createRouter({
    routeTree,
    history: createHashHistory(),
    defaultErrorComponent: ({ error }) => (
        <main>
            <p className="error" role="alert">{(error as Error).message}</p>
            <Link to="/" className="link">Back to sites</Link>
        </main>
    ),
});

declare module "@tanstack/react-router" {
    interface Register { router: typeof router }
}