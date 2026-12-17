import { useState, type FormEvent } from "react";
import { createFileRoute, redirect, useNavigate } from "@tanstack/react-router";
import { api, ApiError, setCsrf} from "../api";
import { Alert, Anchor, Button, Container, PasswordInput, Stack, TextInput, Title } from "@mantine/core";

export const Route = createFileRoute("/login")({
    beforeLoad: async () => {
        if (await api.me().catch(() => null)) throw redirect({ to: "/" });
    },
    component: LoginPage,
});

function LoginPage() {
    const navigate = useNavigate();
    const [mode, setMode] = useState<"login" | "register">("login");
    const [error, setError] = useState("");

    async function submit(e: FormEvent<HTMLFormElement>) {
        e.preventDefault();
        const f = new FormData(e.currentTarget);
        setError("");
        try {
            const fn = mode === "login" ? api.login : api.register;
            const me = await fn(String(f.get("email")), String(f.get("password")));
            setCsrf(me.csrfToken);
            await navigate({ to: "/"});
        } catch (err) {
            const a = err as ApiError;
            setError(Object.values(a.fields)[0] ?? a.message);
        }
    }
    return (
        <Container size={420} my="xl">
            <Title order={1} mb="md">Solar sites</Title>
            <form onSubmit={submit}>
                <Stack gap="sm">
                    <TextInput label="Email" name="email" type="email" required autoComplete="email" />
                    <PasswordInput
                        label="Password"
                        name="password"
                        required
                        minLength={mode === "register" ? 5 : undefined}
                        autoComplete={mode === "login" ? "current-password" : "new-password"}
                    />
                    {error && <Alert color="red">{error}</Alert>}
                    <Button type="submit">
                        {mode === "login" ? "Log in" : "Create account"}
                    </Button>
                </Stack>
            </form>
            <Anchor
                component="button"
                type="button"
                mt="md"
                onClick={() => { setMode(mode === "login" ? "register" : "login"); setError(""); }}
            >
                {mode === "login" ? "Create an account" : "I already have an account"}
            </Anchor>
        </Container>
    );
}