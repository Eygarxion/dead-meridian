package com.eygarxion.deadmeridian.world.structure;

import com.mojang.math.OctahedralGroup;
import net.minecraft.core.Direction;

import java.util.ArrayList;
import java.util.Arrays;
import java.util.List;
import java.util.concurrent.Callable;
import java.util.concurrent.ExecutionException;
import java.util.concurrent.Future;
import java.util.concurrent.LinkedBlockingQueue;
import java.util.concurrent.ThreadPoolExecutor;
import java.util.concurrent.TimeUnit;
import java.util.concurrent.atomic.AtomicInteger;
import java.util.function.IntConsumer;
import java.util.function.IntFunction;


public final class Crew {
    public static final int WIDTH = Math.max(1, Runtime.getRuntime().availableProcessors() - 1);
    private static final ThreadLocal<Boolean> MEMBER = ThreadLocal.withInitial(() -> false);
    private static final ThreadPoolExecutor POOL = pool();

    private Crew() {
    }

    public static void fillRotationTables() {
        for (OctahedralGroup group : OctahedralGroup.values()) {
            for (Direction direction : Direction.values()) {
                group.rotate(direction);
            }
        }
    }

    private static ThreadPoolExecutor pool() {
        AtomicInteger number = new AtomicInteger();
        ClassLoader loader = Crew.class.getClassLoader();
        ThreadPoolExecutor pool = new ThreadPoolExecutor(WIDTH, WIDTH, 5, TimeUnit.SECONDS, new LinkedBlockingQueue<>(), task -> {
            Thread thread = new Thread(() -> {
                MEMBER.set(true);
                task.run();
            }, "Dead Meridian survey " + number.incrementAndGet());
            thread.setDaemon(true);
            thread.setContextClassLoader(loader);
            return thread;
        });
        pool.allowCoreThreadTimeOut(true);
        return pool;
    }

    public static void each(int count, IntConsumer task) {
        int helpers = MEMBER.get() ? 0 : Math.min(WIDTH, count) - 1;
        if (helpers <= 0) {
            for (int i = 0; i < count; i++) {
                task.accept(i);
            }
            return;
        }
        AtomicInteger next = new AtomicInteger();
        Callable<Void> work = () -> {
            for (int i = next.getAndIncrement(); i < count; i = next.getAndIncrement()) {
                task.accept(i);
            }
            return null;
        };
        List<Future<Void>> futures = new ArrayList<>();
        for (int i = 0; i <= helpers; i++) {
            futures.add(POOL.submit(work));
        }
        RuntimeException failure = null;
        boolean interrupted = false;
        for (Future<Void> future : futures) {
            while (true) {
                try {
                    future.get();
                    break;
                } catch (InterruptedException e) {
                    interrupted = true;
                } catch (ExecutionException e) {
                    failure = new IllegalStateException(e.getCause());
                    break;
                }
            }
        }
        if (interrupted) {
            Thread.currentThread().interrupt();
        }
        if (failure != null) {
            throw failure;
        }
    }

    public static <T> List<T> map(int count, IntFunction<T> task) {
        Object[] results = new Object[count];
        each(count, i -> results[i] = task.apply(i));
        @SuppressWarnings("unchecked")
        List<T> list = (List<T>) Arrays.asList(results);
        return list;
    }
}
