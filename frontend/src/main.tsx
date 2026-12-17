import { createRoot } from "react-dom/client";
import { RouterProvider } from "@tanstack/react-router";
import { MantineProvider } from "@mantine/core";
import "@mantine/core/styles.css";
import "@mantine/charts/styles.css";
import { router } from "./router";
import "./styles.css";

createRoot(document.getElementById("root")!).render(
    <MantineProvider>
        <RouterProvider router={router} />
    </MantineProvider>
);