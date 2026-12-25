export type FieldErrors = Partial<{
    firstName: string;
    lastName: string;
    email: string;
    password: string;
    passwordConfirmation: string;
}>;

type RegisterValidationInput = {
    firstName: string;
    lastName: string;
    email: string;
    password: string;
    passwordConfirmation: string;
};

const MIN_PASSWORD_LENGTH = 8;
const MAX_PASSWORD_LENGTH = 128;
const HAS_LOWERCASE = /[a-z]/;
const HAS_UPPERCASE = /[A-Z]/;
const HAS_NUMBER = /\d/;
const HAS_SPECIAL_CHAR = /[^A-Za-z0-9]/;

export function validateRegisterInput(input: RegisterValidationInput): FieldErrors {
    const errors: FieldErrors = {};

    const firstName = input.firstName.trim();
    const lastName = input.lastName.trim();
    const email = input.email.trim();
    const { password, passwordConfirmation } = input;

    if (!firstName) errors.firstName = "First name is required.";
    else if (/\d/.test(firstName)) errors.firstName = "First name cannot contain numbers.";

    if (!lastName) errors.lastName = "Last name is required.";
    else if (/\d/.test(lastName)) errors.lastName = "Last name cannot contain numbers.";

    if (!email) errors.email = "Email is required.";

    if (!password) {
        errors.password = "Password is required.";
    } else if (password.length > MAX_PASSWORD_LENGTH) {
        errors.password = `Password must be at most ${MAX_PASSWORD_LENGTH} characters.`;
    } else {
        const missing: string[] = [];
        if (password.length < MIN_PASSWORD_LENGTH) {
            missing.push(`at least ${MIN_PASSWORD_LENGTH} characters`);
        }
        if (!HAS_LOWERCASE.test(password)) {
            missing.push("a lowercase letter");
        }
        if (!HAS_UPPERCASE.test(password)) {
            missing.push("an uppercase letter");
        }
        if (!HAS_NUMBER.test(password)) {
            missing.push("a number");
        }
        if (!HAS_SPECIAL_CHAR.test(password)) {
            missing.push("a special character");
        }

        if (missing.length > 0) {
            errors.password = `Password must include ${missing.join(", ")}.`;
        }
    }

    if (!passwordConfirmation) {
        errors.passwordConfirmation = "Please confirm your password.";
    } else if (password !== passwordConfirmation) {
        errors.passwordConfirmation = "Passwords do not match.";
    }

    return errors;
}