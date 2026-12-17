<script setup lang="ts">
import { ALargeSmall } from 'lucide-vue-next';
import { useTextScale } from '~/composables/useTextScale';

// A−/A+ text resizing for the elderly-first audience. Adds to (never replaces)
// browser pinch-zoom. Persists via useTextScale.
const { increase, decrease, reset, canIncrease, canDecrease, isDefault } = useTextScale();
</script>

<template>
    <div class="border-border flex items-center gap-0.5 rounded-md border p-0.5" role="group" aria-label="Text size">
        <button
            @click="decrease()"
            :disabled="!canDecrease()"
            aria-label="Decrease text size"
            class="focus-visible:ring-ring text-muted-foreground enabled:hover:text-foreground enabled:hover:bg-accent inline-flex min-h-8 min-w-8 cursor-pointer items-center justify-center rounded outline-none focus-visible:ring-2 disabled:cursor-default"
        >
            <ALargeSmall class="h-3.5 w-3.5" aria-hidden="true" />
        </button>
        <button
            @click="reset()"
            :disabled="isDefault()"
            aria-label="Reset text size"
            class="focus-visible:ring-ring text-muted-foreground enabled:hover:text-foreground enabled:hover:bg-accent inline-flex min-h-8 min-w-8 cursor-pointer items-center justify-center rounded outline-none focus-visible:ring-2 disabled:cursor-default"
        >
            <ALargeSmall class="h-5 w-5" aria-hidden="true" />
        </button>
        <button
            @click="increase()"
            :disabled="!canIncrease()"
            aria-label="Increase text size"
            class="focus-visible:ring-ring text-muted-foreground enabled:hover:text-foreground enabled:hover:bg-accent inline-flex min-h-8 min-w-8 cursor-pointer items-center justify-center rounded outline-none focus-visible:ring-2 disabled:cursor-default"
        >
            <ALargeSmall class="h-6 w-6" aria-hidden="true" />
        </button>
    </div>
</template>
