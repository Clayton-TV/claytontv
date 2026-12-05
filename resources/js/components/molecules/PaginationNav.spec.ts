import PaginationNav from '@/molecules/PaginationNav.vue';
import { mount } from '@vue/test-utils';
import { afterEach, describe, expect, it, vi } from 'vitest';

vi.mock('@inertiajs/vue3', () => ({ router: { get: vi.fn() } }));

const disabledPages = (wrapper: ReturnType<typeof mount>) =>
    wrapper
        .findAll('button[disabled]')
        .map((b) => b.text())
        .filter((t) => /^\d+$/.test(t));

describe('PaginationNav', () => {
    afterEach(() => window.history.replaceState({}, '', '/'));

    it('treats the server-provided page as current, not the requested URL page', () => {
        // ?page=99999 was clamped by the server to the last page (3)
        window.history.replaceState({}, '', '/?page=99999');
        const wrapper = mount(PaginationNav, { props: { page: 3, numPages: 3, hasPrevPage: true, hasNextPage: false } });
        expect(new Set(disabledPages(wrapper))).toEqual(new Set(['3']));
    });

    it('falls back to the URL when no page prop is given', () => {
        window.history.replaceState({}, '', '/?page=2');
        const wrapper = mount(PaginationNav, { props: { numPages: 3, hasPrevPage: true, hasNextPage: true } });
        expect(new Set(disabledPages(wrapper))).toEqual(new Set(['2']));
    });
});
