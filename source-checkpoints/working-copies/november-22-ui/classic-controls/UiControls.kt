package org.packrag.product

import androidx.annotation.DrawableRes
import androidx.compose.foundation.BorderStroke
import androidx.compose.foundation.layout.*
import androidx.compose.foundation.shape.RoundedCornerShape
import androidx.compose.material3.*
import androidx.compose.runtime.Composable
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.platform.testTag
import androidx.compose.ui.res.painterResource
import androidx.compose.ui.semantics.heading
import androidx.compose.ui.semantics.semantics
import androidx.compose.ui.unit.dp

@Composable
internal fun UiIcon(@DrawableRes icon: Int, label: String? = null, size: Int = 22) {
    Icon(painterResource(icon), contentDescription = label, modifier = Modifier.size(size.dp))
}

@Composable
internal fun DetailToolbar(
    title: String,
    backTag: String,
    backLabel: String,
    onBack: () -> Unit,
    enabled: Boolean = true,
    onCopy: (() -> Unit)? = null,
) {
    Row(
        Modifier.fillMaxWidth().heightIn(min = 56.dp).padding(horizontal = 8.dp, vertical = 4.dp),
        verticalAlignment = Alignment.CenterVertically,
    ) {
        IconButton(onBack, enabled = enabled, modifier = Modifier.size(48.dp).testTag(backTag)) {
            UiIcon(R.drawable.pr_back, backLabel)
        }
        Text(
            title, Modifier.weight(1f).padding(horizontal = 8.dp).semantics { heading() }
                .then(if (backTag == "local-assets-back") Modifier.testTag("local-assets-title") else Modifier),
            style = MaterialTheme.typography.titleMedium,
        )
        if (onCopy != null) {
            IconButton(onCopy, modifier = Modifier.size(48.dp).testTag("copy-source")) {
                UiIcon(R.drawable.pr_copy, "Copy passage")
            }
        }
    }
    HorizontalDivider(color = MaterialTheme.colorScheme.onSurface.copy(alpha = 0.12f))
}

@Composable
internal fun NavigationRow(
    title: String,
    @DrawableRes icon: Int,
    onClick: () -> Unit,
    modifier: Modifier = Modifier,
    subtitle: String? = null,
    enabled: Boolean = true,
) {
    val colors = MaterialTheme.colorScheme
    Surface(
        onClick,
        modifier = modifier.fillMaxWidth(),
        enabled = enabled,
        shape = RoundedCornerShape(14.dp),
        color = colors.surfaceContainer,
        contentColor = colors.onSurface,
    ) {
        Row(
            Modifier.fillMaxWidth().heightIn(min = 48.dp).padding(horizontal = 14.dp, vertical = 10.dp),
            verticalAlignment = Alignment.CenterVertically,
            horizontalArrangement = Arrangement.spacedBy(12.dp),
        ) {
            UiIcon(icon)
            Column(Modifier.weight(1f), verticalArrangement = Arrangement.spacedBy(3.dp)) {
                Text(title, style = MaterialTheme.typography.bodyMedium)
                subtitle?.let { Text(it, style = MaterialTheme.typography.bodySmall, color = colors.onSurfaceVariant) }
            }
            UiIcon(R.drawable.pr_next, size = 18)
        }
    }
}

@Composable
internal fun SecondaryAction(
    title: String,
    onClick: () -> Unit,
    modifier: Modifier = Modifier,
    enabled: Boolean = true,
    @DrawableRes icon: Int? = null,
) {
    OutlinedButton(
        onClick = onClick,
        modifier = modifier.heightIn(min = 48.dp),
        enabled = enabled,
        shape = RoundedCornerShape(14.dp),
        border = BorderStroke(1.dp, MaterialTheme.colorScheme.onSurface.copy(alpha = 0.2f)),
        contentPadding = PaddingValues(horizontal = 14.dp, vertical = 8.dp),
    ) {
        icon?.let { UiIcon(it, size = 18); Spacer(Modifier.width(8.dp)) }
        Text(title)
    }
}
