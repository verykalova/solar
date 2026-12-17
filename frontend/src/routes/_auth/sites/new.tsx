import { createFileRoute } from "@tanstack/react-router";
import { SiteFormPage } from "../../../site_page";

export const Route = createFileRoute("/_auth/sites/new")({
    component: () => <SiteFormPage />,
});