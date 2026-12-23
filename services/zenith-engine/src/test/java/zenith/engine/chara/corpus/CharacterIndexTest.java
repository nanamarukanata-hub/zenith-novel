package zenith.engine.chara.corpus;

import java.util.ArrayList;
import java.util.Comparator;
import java.util.List;
import org.junit.jupiter.api.Test;
import zenith.engine.chara.model.LineEntry;
import zenith.engine.chara.model.SearchHit;
import static org.junit.jupiter.api.Assertions.*;
import static org.mockito.Mockito.*;

class CharacterIndexTest {
    private CharacterIndex build(List<LineEntry> rows) {
        CorpusLoader loader = mock(CorpusLoader.class);
        when(loader.entries()).thenReturn(List.copyOf(rows));
        CharacterIndex index = new CharacterIndex(loader);
        index.build();
        return index;
    }

    @Test
    void voiceProfileRespectsScopeIndependentlyOfSampleLimit() {
        var index = build(List.of(
            new LineEntry("a", "A", "early", "first", "one", "僕です"),
            new LineEntry("a", "A", "early", "first", "two", "僕だ"),
            new LineEntry("a", "Later", "early", "last", "three", "俺だ！"),
            new LineEntry("a", "Other", "late", "first", "four", "私だ！")));
        var voice = index.voice("a", "early", "first", 1);
        assertEquals(2, voice.profile().lines());
        assertEquals(1, voice.samples().size());
        assertEquals(List.of("A"), voice.names());
        assertEquals(List.of("early"), voice.works());
        assertEquals(List.of("僕"), voice.profile().pronouns().stream()
            .map(p -> p.pronoun()).toList());
        assertEquals(0.0, voice.profile().exclamationRate());
        var empty = index.voice("a", "missing", null, 20);
        assertEquals(0, empty.profile().lines());
        assertTrue(empty.names().isEmpty());
        assertTrue(empty.works().isEmpty());
        assertTrue(empty.samples().isEmpty());
        assertEquals(4, index.voice("a", null, null, 20).profile().lines());
    }

    @Test
    void boundedSearchMatchesStableFullSort() {
        List<LineEntry> rows = new ArrayList<>();
        List<SearchHit> expected = new ArrayList<>();
        for (int i = 0; i < 2000; i++) {
            String source = "row-" + i;
            String line = "灯".repeat(i % 10 + 1);
            rows.add(new LineEntry("a", "A", "work", "scene", source, line));
            expected.add(new SearchHit("a", "A", "work", "scene", source, line, line.length() * 3));
        }
        expected.sort(Comparator.comparingInt(SearchHit::score).reversed());
        var index = build(rows);
        for (int k : new int[]{0, 1, 20, 200, 250}) {
            assertEquals(expected.subList(0, Math.max(1, Math.min(k, 200))),
                         index.search("灯", null, null, null, k));
        }
        assertTrue(index.search(" ", null, null, null, 20).isEmpty());
        assertTrue(index.search("灯", null, "missing", null, 20).isEmpty());
        index.build();
        assertEquals(2000, index.voice("a", null, null, 1).profile().lines());
    }
}
