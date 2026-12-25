package org.packrag.product

import androidx.annotation.DrawableRes
import androidx.compose.foundation.BorderStroke
import androidx.compose.foundation.isSystemInDarkTheme
import androidx.compose.foundation.layout.*
import androidx.compose.foundation.rememberScrollState
import androidx.compose.foundation.shape.RoundedCornerShape
import androidx.compose.foundation.verticalScroll
import androidx.compose.material3.*
import androidx.compose.runtime.Composable
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.graphics.Color
import androidx.compose.ui.platform.testTag
import androidx.compose.ui.res.painterResource
import androidx.compose.ui.semantics.heading
import androidx.compose.ui.semantics.semantics
import androidx.compose.ui.text.TextStyle
import androidx.compose.ui.text.font.FontFamily
import androidx.compose.ui.text.font.FontWeight
import androidx.compose.ui.unit.dp
import androidx.compose.ui.unit.sp

private val DayColors = lightColorScheme(
    primary = Color(0xFF215D49),
    onPrimary = Color.White,
    primaryContainer = Color(0xFFDEEEE4),
    onPrimaryContainer = Color(0xFF194331),
    background = Color(0xFFFAF9F4),
    onBackground = Color(0xFF1D2B24),
    surface = Color(0xFFFFFEFB),
    onSurface = Color(0xFF1D2B24),
    surfaceVariant = Color(0xFFEAEFE9),
    onSurfaceVariant = Color(0xFF526157),
    surfaceContainerLowest = Color(0xFFFFFFFF),
    surfaceContainerLow = Color(0xFFF5F5EF),
    surfaceContainer = Color(0xFFEEF1EA),
    surfaceContainerHigh = Color(0xFFE7EDE6),
    surfaceContainerHighest = Color(0xFFDFE7DF),
    outline = Color(0xFF75847A),
    outlineVariant = Color(0xFFD9E2D8),
    secondaryContainer = Color(0xFFE9EEE7),
    onSecondaryContainer = Color(0xFF304336),
    tertiaryContainer = Color(0xFFF7E9D1),
    onTertiaryContainer = Color(0xFF533C1B),
    errorContainer = Color(0xFFFBE7E2),
    onErrorContainer = Color(0xFF782E26),
)

private val NightColors = darkColorScheme(
    primary = Color(0xFF9EDDBD),
    onPrimary = Color(0xFF0D3828),
    primaryContainer = Color(0xFF244337),
    onPrimaryContainer = Color(0xFFCCF4DE),
    background = Color(0xFF151C18),
    onBackground = Color(0xFFE8EFE8),
    surface = Color(0xFF1D2721),
    onSurface = Color(0xFFE8EFE8),
    surfaceVariant = Color(0xFF303E35),
    onSurfaceVariant = Color(0xFFB8C8BB),
    surfaceContainerLowest = Color(0xFF111713),
    surfaceContainerLow = Color(0xFF1B241E),
    surfaceContainer = Color(0xFF222E27),
    surfaceContainerHigh = Color(0xFF2B382F),
    surfaceContainerHighest = Color(0xFF334136),
    outline = Color(0xFF87998A),
    outlineVariant = Color(0xFF39473D),
    secondaryContainer = Color(0xFF29392F),
    onSecondaryContainer = Color(0xFFD6EADD),
    tertiaryContainer = Color(0xFF4D3E27),
    onTertiaryContainer = Color(0xFFF7E3BE),
    errorContainer = Color(0xFF542D28),
    onErrorContainer = Color(0xFFFFD8D0),
)

private val ReadingTypography = Typography(
    headlineMedium = TextStyle(
        fontFamily = FontFamily.Serif,
        fontSize = 34.sp,
        lineHeight = 40.sp,
        fontWeight = FontWeight.Medium,
        letterSpacing = (-0.6).sp,
    ),
    titleLarge = TextStyle(fontSize = 22.sp, lineHeight = 28.sp, fontWeight = FontWeight.SemiBold),
    titleMedium = TextStyle(fontSize = 16.sp, lineHeight = 23.sp, fontWeight = FontWeight.SemiBold),
    bodyLarge = TextStyle(fontSize = 16.sp, lineHeight = 26.sp),
    bodyMedium = TextStyle(fontSize = 14.sp, lineHeight = 21.sp),
    labelLarge = TextStyle(fontSize = 14.sp, lineHeight = 20.sp, fontWeight = FontWeight.SemiBold),
    labelMedium = TextStyle(fontSize = 12.sp, lineHeight = 17.sp, fontWeight = FontWeight.SemiBold),
)

@Composable
internal fun PackRagTheme(content: @Composable () -> Unit) {
    MaterialTheme(
        colorScheme = if (isSystemInDarkTheme()) NightColors else DayColors,
        typography = ReadingTypography,
        content = content,
    )
}

@Composable
internal fun ProductIcon(
    @DrawableRes icon: Int,
    description: String? = null,
    modifier: Modifier = Modifier,
) {
    Icon(painterResource(icon), contentDescription = description, modifier = modifier.size(22.dp))
}

@Composable
internal fun AccentTile(@DrawableRes icon: Int, modifier: Modifier = Modifier) {
    Surface(
        modifier = modifier.size(44.dp),
        shape = RoundedCornerShape(15.dp),
        color = MaterialTheme.colorScheme.primaryContainer,
        contentColor = MaterialTheme.colorScheme.onPrimaryContainer,
    ) {
        Box(contentAlignment = Alignment.Center) { ProductIcon(icon) }
    }
}

@Composable
internal fun ScreenHeader(
    title: String,
    onBack: () -> Unit,
    backTag: String,
    backDescription: String = "Back",
    backEnabled: Boolean = true,
    actions: @Composable RowScope.() -> Unit = {},
) {
    Row(
        Modifier.fillMaxWidth().heightIn(min = 60.dp).padding(horizontal = 10.dp, vertical = 4.dp),
        verticalAlignment = Alignment.CenterVertically,
    ) {
        IconButton(onBack, enabled = backEnabled, modifier = Modifier.size(48.dp).testTag(backTag)) {
            ProductIcon(R.drawable.pr_back, backDescription)
        }
        Text(title, Modifier.weight(1f).padding(horizontal = 8.dp).semantics { heading() },
            style = MaterialTheme.typography.titleLarge)
        actions()
    }
    HorizontalDivider(color = MaterialTheme.colorScheme.outlineVariant)
}

@Composable
internal fun ScrollPage(content: @Composable ColumnScope.() -> Unit) {
    Column(
        Modifier.widthIn(max = 680.dp).fillMaxWidth().fillMaxHeight()
            .verticalScroll(rememberScrollState()).testTag("product-body")
            .padding(horizontal = 20.dp, vertical = 22.dp),
        verticalArrangement = Arrangement.spacedBy(16.dp),
        content = content,
    )
}

@Composable
internal fun MenuRow(
    title: String,
    @DrawableRes icon: Int,
    onClick: () -> Unit,
    modifier: Modifier = Modifier,
    subtitle: String? = null,
    enabled: Boolean = true,
) {
    Surface(
        onClick = onClick,
        enabled = enabled,
        modifier = modifier.fillMaxWidth(),
        color = MaterialTheme.colorScheme.surface,
        shape = RoundedCornerShape(18.dp),
        border = BorderStroke(1.dp, MaterialTheme.colorScheme.outlineVariant),
    ) {
        Row(
            Modifier.fillMaxWidth().heightIn(min = 60.dp).padding(horizontal = 14.dp, vertical = 10.dp),
            verticalAlignment = Alignment.CenterVertically,
            horizontalArrangement = Arrangement.spacedBy(12.dp),
        ) {
            AccentTile(icon)
            Column(Modifier.weight(1f), verticalArrangement = Arrangement.spacedBy(2.dp)) {
                Text(title, style = MaterialTheme.typography.titleMedium)
                subtitle?.let {
                    Text(it, style = MaterialTheme.typography.bodyMedium, color = MaterialTheme.colorScheme.onSurfaceVariant)
                }
            }
            ProductIcon(R.drawable.pr_next)
        }
    }
}

@Composable
internal fun NoticeCard(
    title: String,
    detail: String,
    modifier: Modifier = Modifier,
    actionLabel: String? = null,
    onAction: (() -> Unit)? = null,
) {
    Surface(
        modifier = modifier.fillMaxWidth(),
        shape = RoundedCornerShape(18.dp),
        color = MaterialTheme.colorScheme.surfaceContainer,
    ) {
        Column(Modifier.padding(16.dp), verticalArrangement = Arrangement.spacedBy(4.dp)) {
            Text(title, style = MaterialTheme.typography.titleMedium)
            Text(detail, style = MaterialTheme.typography.bodyMedium, color = MaterialTheme.colorScheme.onSurfaceVariant)
            if (actionLabel != null && onAction != null) {
                TextButton(onAction, modifier = Modifier.heightIn(min = 48.dp)) { Text(actionLabel) }
            }
        }
    }
}
