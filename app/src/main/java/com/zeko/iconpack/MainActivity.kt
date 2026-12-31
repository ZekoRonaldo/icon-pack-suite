package com.zeko.iconpack

import android.app.Activity
import android.graphics.Color
import android.graphics.drawable.GradientDrawable
import android.os.Bundle
import android.text.Editable
import android.text.TextWatcher
import android.view.Gravity
import android.view.View
import android.view.ViewGroup
import android.widget.EditText
import android.widget.ImageView
import android.widget.LinearLayout
import android.widget.ScrollView
import android.widget.TextView

/**
 * Shared pack screen, plain Views on purpose. It exists so the pack is not a black box: it lists
 * what the pack contains, lets you search it, and says how to apply it. No Compose: the pack
 * carries no code worth a 20MB dex, and this screen is all it needs.
 */
class MainActivity : Activity() {

    private lateinit var names: List<String>
    private lateinit var grid: LinearLayout
    private lateinit var count: TextView

    override fun onCreate(savedInstanceState: Bundle?) {
        super.onCreate(savedInstanceState)
        val packName = getString(R.string.pack_name)
        names = resources.getStringArray(R.array.icon_names).toList()

        val root = LinearLayout(this).apply {
            orientation = LinearLayout.VERTICAL
            setBackgroundColor(Color.WHITE)
        }
        root.addView(title("$packName icons"))
        root.addView(card(getString(R.string.apply_title), getString(R.string.apply_steps), 0xFFF3F4F8.toInt()))
        root.addView(card(getString(R.string.probe_title), getString(R.string.probe_body), 0xFFFFF6E5.toInt()))

        val search = EditText(this).apply {
            hint = getString(R.string.search_hint)
            setSingleLine()
            setPadding(dp(12), dp(10), dp(12), dp(10))
        }
        root.addView(search, matchWidth(top = 8, bottom = 8))

        count = TextView(this).apply {
            setTextColor(0xFF6B7280.toInt())
            textSize = 13f
        }
        root.addView(count, matchWidth(top = 0, bottom = 4))

        grid = LinearLayout(this).apply { orientation = LinearLayout.VERTICAL }
        root.addView(grid, matchWidth(top = 0, bottom = 12))

        root.addView(card(getString(R.string.licence_title), getString(R.string.licence_body), 0xFFF3F4F8.toInt()))
        root.addView(TextView(this).apply {
            text = "No internet permission. No ads. No analytics."
            textSize = 12f
            setTextColor(0xFF6B7280.toInt())
            setPadding(0, dp(4), 0, dp(24))
        }, matchWidth(top = 0, bottom = 0))

        setContentView(ScrollView(this).apply { addView(root) })
        render(names)

        search.addTextChangedListener(object : TextWatcher {
            override fun beforeTextChanged(s: CharSequence?, a: Int, b: Int, c: Int) {}
            override fun onTextChanged(s: CharSequence?, a: Int, b: Int, c: Int) {}
            override fun afterTextChanged(s: Editable?) {
                val q = s?.toString()?.trim().orEmpty()
                render(names.filter { it.contains(q, ignoreCase = true) })
            }
        })
    }

    private fun render(shown: List<String>) {
        grid.removeAllViews()
        count.text = "${shown.size} of ${names.size} icons"
        var row: LinearLayout? = null
        shown.forEachIndexed { i, name ->
            if (i % 4 == 0) {
                row = LinearLayout(this).apply {
                    orientation = LinearLayout.HORIZONTAL
                    layoutParams = LinearLayout.LayoutParams(
                        ViewGroup.LayoutParams.MATCH_PARENT, ViewGroup.LayoutParams.WRAP_CONTENT
                    )
                }
                grid.addView(row)
            }
            row!!.addView(cell(name))
        }
        repeat((4 - shown.size % 4) % 4) { row?.addView(spacer()) }
    }

    private fun cell(name: String): View {
        val cell = LinearLayout(this).apply {
            orientation = LinearLayout.VERTICAL
            gravity = Gravity.CENTER_HORIZONTAL
            setPadding(dp(6), dp(8), dp(6), dp(8))
            layoutParams = LinearLayout.LayoutParams(0, ViewGroup.LayoutParams.WRAP_CONTENT, 1f)
        }
        val id = resources.getIdentifier(name, "drawable", packageName)
        val icon = ImageView(this).apply {
            scaleType = ImageView.ScaleType.FIT_CENTER
            if (id != 0) setImageResource(id)
        }
        cell.addView(icon, LinearLayout.LayoutParams(dp(60), dp(60)))
        cell.addView(TextView(this).apply {
            text = name.replaceFirstChar { it.uppercase() }
            textSize = 11f
            gravity = Gravity.CENTER_HORIZONTAL
            maxLines = 2
            setTextColor(0xFF1F2430.toInt())
        })
        return cell
    }

    private fun spacer() = View(this).apply {
        layoutParams = LinearLayout.LayoutParams(0, 1, 1f)
    }

    private fun title(text: String) = TextView(this).apply {
        this.text = text
        textSize = 20f
        setTextColor(0xFF111827.toInt())
        setPadding(0, dp(16), 0, dp(8))
    }

    private fun card(heading: String, body: String, bg: Int): View {
        val box = LinearLayout(this).apply {
            orientation = LinearLayout.VERTICAL
            background = GradientDrawable().apply {
                setColor(bg)
                cornerRadius = dp(16).toFloat()
            }
            setPadding(dp(16), dp(16), dp(16), dp(16))
        }
        box.addView(TextView(this).apply {
            text = heading
            textSize = 16f
            setTypeface(typeface, android.graphics.Typeface.BOLD)
            setTextColor(0xFF111827.toInt())
        })
        box.addView(TextView(this).apply {
            text = body
            textSize = 14f
            setLineSpacing(dp(4).toFloat(), 1f)
            setTextColor(0xFF374151.toInt())
            setPadding(0, dp(6), 0, 0)
        })
        val lp = LinearLayout.LayoutParams(
            ViewGroup.LayoutParams.MATCH_PARENT, ViewGroup.LayoutParams.WRAP_CONTENT
        )
        lp.setMargins(0, dp(8), 0, dp(8))
        box.layoutParams = lp
        return box
    }

    private fun matchWidth(top: Int, bottom: Int) = LinearLayout.LayoutParams(
        ViewGroup.LayoutParams.MATCH_PARENT, ViewGroup.LayoutParams.WRAP_CONTENT
    ).apply { setMargins(0, dp(top), 0, dp(bottom)) }

    private fun dp(v: Int): Int = (v * resources.displayMetrics.density).toInt()
}
