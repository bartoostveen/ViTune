package app.vitune.providers.utils

import kotlinx.coroutines.CancellationException
import kotlinx.coroutines.CoroutineScope
import kotlinx.coroutines.ensureActive

inline fun <T> runCatchingCancellable(block: () -> T) =
    runCatching(block).takeIf { it.exceptionOrNull() !is CancellationException }

context(c: CoroutineScope)
fun <T> Result<T>.ensureActive(): Result<T> =
    onFailure { if (it is CancellationException) c.ensureActive() }
