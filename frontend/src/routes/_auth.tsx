import { createFileRoute, Link, Outlet, redirect, useNavigate } from "@tanstack/react-router";
import { Anchor, Container, Divider, Group, Text } from "@mantine/core";
import { api, setCsrf } from "../api";


export const Route = createFileRoute("/_auth")({
    beforeLoad: async () => {
        const me = await api.me().catch(() => null);
        if (!me) throw redirect({ to: "/login" });
        setCsrf(me.csrfToken);
        return { email: me.email };
    },
    component: AuthLayout,
});

function AuthLayout() {
    const { email } = Route.useRouteContext();
    const navigate = useNavigate();

    async function logout() {
        await api.logout();
        setCsrf("");
        await navigate({ to: "/login" });
    }

    return (
        <Container size="md" py="md">
            <Group justify="space-between" mb="xs">
                <Anchor component={Link} to="/" fw={700} c="inherit" underline="never">
                    Solar sites
                </Anchor>
                <Group gap="xs">
                    <Text size="sm" c="dimmed">{email}</Text>
                    <Anchor component="button" type="button" size="sm" onClick={logout}>
                        Log out
                    </Anchor>
                </Group>
            </Group>
            <Divider mb="lg" />
            <Outlet />
        </Container>
    );
}