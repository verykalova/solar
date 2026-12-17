import { createFileRoute } from "@tanstack/react-router";
import { api } from "../../../../api";
import { SiteFormPage } from "../../../../site_page";

export const Route = createFileRoute("/_auth/sites/$siteId/edit")({
  loader: ({ params }) => api.site(params.siteId),
  component: () => <SiteFormPage site={Route.useLoaderData()} />,
});

